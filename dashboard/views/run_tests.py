"""Run Tests 测试执行页面。"""

from __future__ import annotations

from urllib.parse import urlparse

import streamlit as st

from config import settings
from config.user_settings import load_user_settings
from core.test_runner import (
    MODULES_BY_KEY,
    TEST_MODULES,
    TestRunner,
    TestRunnerError,
)
from dashboard.ui_helpers import format_duration, format_timestamp
from database import DatabaseManager, DatabaseManagerError

DEFAULT_MODULE_KEYS = ["homepage", "login", "search", "cart"]


def _module_label(key: str) -> str:
    module = MODULES_BY_KEY.get(key)
    if module is None:
        return key
    return f"{module.label}（{module.path}）"


def render() -> None:
    st.title("🚀 Run Tests")
    st.caption("选择测试模块并发起 pytest 执行；运行过程会实时显示控制台输出。")

    user_settings = load_user_settings()
    selected_keys = st.multiselect(
        "选择测试模块",
        options=[module.key for module in TEST_MODULES],
        default=DEFAULT_MODULE_KEYS,
        format_func=_module_label,
    )
    target_url = st.text_input(
        "目标网站 URL",
        value=user_settings.base_url,
    )
    st.caption(
        f"界面默认参数：{'无头模式' if user_settings.headless else '显示浏览器窗口'}，"
        f"超时 {user_settings.timeout_ms} ms。可在 Settings 中修改。"
    )

    if target_url.strip().rstrip("/") != settings.BASE_URL.rstrip("/"):
        st.info(
            "目标站点与项目默认站点不同。当前页面对象按 Practice Software Testing "
            "编写，请确认目标站点包含相同结构的页面元素。"
        )
    if "login" in selected_keys and not (
        settings.TEST_USER_EMAIL and settings.TEST_USER_PASSWORD
    ):
        st.warning("未配置登录凭据，登录模块中依赖有效账号的测试会被跳过。")

    submit = st.button(
        "开始执行测试",
        type="primary",
        disabled=not selected_keys,
    )
    if not submit:
        if not selected_keys:
            st.caption("请至少选择一个测试模块。")
        return

    parsed_url = urlparse(target_url.strip())
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        st.error("目标 URL 必须是有效的 http:// 或 https:// 地址。")
        return

    runner = TestRunner()
    result = None
    with st.status("正在运行测试...", expanded=True) as status:
        log_placeholder = st.empty()
        log_lines: list[str] = []

        def handle_output(line: str) -> None:
            log_lines.append(line)
            log_placeholder.code("\n".join(log_lines[-300:]), language=None)

        try:
            result = runner.run(
                selected_keys,
                target_url=target_url,
                headless=user_settings.headless,
                timeout_ms=user_settings.timeout_ms,
                on_output=handle_output,
            )
        except TestRunnerError as exc:
            status.update(label="测试启动失败", state="error", expanded=True)
            st.error(str(exc))
        else:
            if result.return_code == 0:
                status.update(
                    label=f"测试执行完成 · {format_duration(result.duration_ms)}",
                    state="complete",
                    expanded=False,
                )
            else:
                status.update(
                    label=f"测试执行结束 · 退出码 {result.return_code}",
                    state="error",
                    expanded=True,
                )

    if result is None:
        return

    database = DatabaseManager()
    try:
        summary = database.get_run_summary(result.run_id)
    except DatabaseManagerError as exc:
        st.error(f"读取本次运行历史失败：{exc}")
        return
    if summary is None:
        st.error("测试进程已结束，但历史数据库中没有找到本次运行记录。")
        return

    if result.return_code == 0:
        st.success("测试运行完成，结果已写入 SQLite 历史。")
    else:
        st.error("测试运行完成，但存在失败或错误；请查看日志和 Test Reports。")

    metric_columns = st.columns(4)
    metric_columns[0].metric("用例总数", summary.total)
    metric_columns[1].metric("通过", summary.passed)
    metric_columns[2].metric("失败", summary.failed)
    metric_columns[3].metric("跳过", summary.skipped)
    st.caption(f"运行 ID：{summary.id}")
    st.caption(f"目标站点：{summary.target_url}")
    st.caption(f"开始时间：{format_timestamp(summary.started_at)}")
    st.caption(f"执行耗时：{format_duration(result.duration_ms)}")
    st.caption(f"HTML 报告：{summary.report_path or '未生成'}")
    st.info("可在 Test Reports 页面查看本次运行的失败详情、截图、归档报告和批次对比。")
    with st.expander("查看执行命令"):
        st.code(" ".join(result.command), language=None)
