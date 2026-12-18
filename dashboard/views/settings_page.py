"""Settings 设置页面。"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config import settings
from config.user_settings import (
    MAX_TIMEOUT_MS,
    MIN_TIMEOUT_MS,
    USER_SETTINGS_PATH,
    UserSettings,
    load_user_settings,
    save_user_settings,
)
from dashboard.ui_helpers import set_flash


def render() -> None:
    st.title("⚙️ Settings")
    st.caption("调整界面发起测试时的默认参数，并查看本地环境信息。")

    current = load_user_settings()
    st.subheader("运行默认值")
    st.caption("这些设置只影响从 Run Tests 页面发起的测试，不会修改 .env 或 Python 配置。")
    with st.form("settings_form"):
        base_url = st.text_input("默认目标 URL", value=current.base_url)
        headless = st.toggle(
            "无头模式（后台运行，不显示浏览器窗口）",
            value=current.headless,
        )
        timeout_ms = st.number_input(
            "测试超时时间（毫秒）",
            min_value=MIN_TIMEOUT_MS,
            max_value=MAX_TIMEOUT_MS,
            value=current.timeout_ms,
            step=1_000,
        )
        submitted = st.form_submit_button("保存设置", type="primary")

    if submitted:
        try:
            save_user_settings(
                UserSettings(
                    base_url=base_url.strip(),
                    headless=bool(headless),
                    timeout_ms=int(timeout_ms),
                )
            )
        except (OSError, ValueError) as exc:
            st.error(f"保存失败：{exc}")
        else:
            set_flash("success", "运行默认设置已保存。")
            st.rerun()

    if st.button("恢复为环境默认值"):
        try:
            save_user_settings(UserSettings.defaults())
        except (OSError, ValueError) as exc:
            st.error(f"恢复失败：{exc}")
        else:
            set_flash("success", "已恢复为环境默认设置。")
            st.rerun()

    st.divider()
    st.subheader("登录凭据")
    credentials_ready = bool(
        settings.TEST_USER_EMAIL and settings.TEST_USER_PASSWORD
    )
    if credentials_ready:
        st.success("已检测到登录凭据，登录测试可以正常执行。")
    else:
        st.warning("未检测到登录凭据，依赖有效账号的登录测试会被跳过。")
    st.caption("凭据从本地 .env 文件读取，不会显示在界面中，也不会提交到 Git。")
    st.code(
        "WEBTEST_USER_EMAIL=<demo email>\n"
        "WEBTEST_USER_PASSWORD=<demo password>",
        language=None,
    )
    st.caption(f"凭据文件：{(settings.PROJECT_ROOT / '.env').as_posix()}")

    st.divider()
    st.subheader("数据与文件位置")
    path_rows = [
        {"项目": "项目根目录", "路径": str(settings.PROJECT_ROOT)},
        {"项目": "SQLite 数据库", "路径": str(settings.DATABASE_PATH)},
        {"项目": "HTML 报告目录", "路径": str(settings.REPORTS_DIR)},
        {"项目": "报告归档目录", "路径": str(settings.REPORTS_DIR / "archive")},
        {"项目": "失败截图目录", "路径": str(settings.SCREENSHOTS_DIR)},
        {"项目": "界面设置文件", "路径": str(USER_SETTINGS_PATH)},
    ]
    st.dataframe(pd.DataFrame(path_rows), hide_index=True)
    st.caption("SQLite 数据库、报告、截图和界面设置文件均被 .gitignore 忽略。")

    with st.expander("环境默认值"):
        st.write(f"默认站点：{settings.BASE_URL}")
        st.write(f"默认无头模式：{settings.HEADLESS}")
        st.write(f"默认超时时间：{settings.DEFAULT_TIMEOUT_MS} ms")
        st.caption(
            "这些值来自环境变量或 config/settings.py。"
            "可以在 Run Tests 页面为单次运行传入目标 URL。"
        )
