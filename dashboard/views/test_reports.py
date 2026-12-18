"""Test Reports 测试报告与历史页面。"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config import settings
from dashboard.ui_helpers import (
    error_summary,
    format_duration,
    format_timestamp,
    project_path,
    run_label,
    status_text,
)
from database import DatabaseManager
from database.models import RunSummary, TestComparison


def _comparison_change(
    status_a: str | None,
    status_b: str | None,
) -> str:
    if status_a is None and status_b is not None:
        return "🆕 新增"
    if status_a is not None and status_b is None:
        return "➖ 未执行"
    if status_a == status_b:
        return "➖ 无变化"
    if status_b == "PASS":
        return "✅ 改善"
    if status_a == "PASS" and status_b == "FAIL":
        return "❌ 恶化"
    return "🔄 变化"


def _duration_delta(
    duration_a_ms: int | None,
    duration_b_ms: int | None,
) -> str:
    if duration_a_ms is None or duration_b_ms is None:
        return "-"
    delta = duration_b_ms - duration_a_ms
    return f"{delta:+d} ms"


def _comparison_rows(
    comparisons: list[TestComparison],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for comparison in comparisons:
        rows.append(
            {
                "用例 ID": comparison.test_case_id,
                "用例名称": comparison.test_case_name,
                "基线状态": status_text(comparison.status_a),
                "当前状态": status_text(comparison.status_b),
                "变化": _comparison_change(
                    comparison.status_a,
                    comparison.status_b,
                ),
                "基线耗时": format_duration(comparison.duration_a_ms),
                "当前耗时": format_duration(comparison.duration_b_ms),
                "耗时变化": _duration_delta(
                    comparison.duration_a_ms,
                    comparison.duration_b_ms,
                ),
            }
        )
    return rows


def _render_run_detail(
    database: DatabaseManager,
    summaries: dict[str, RunSummary],
    runs: list[RunSummary],
) -> None:
    selected_id = st.selectbox(
        "选择测试运行",
        options=[run.id for run in runs],
        format_func=lambda run_id: run_label(summaries[run_id]),
        key="report_detail_run",
    )
    summary = summaries[selected_id]

    metric_columns = st.columns(4)
    metric_columns[0].metric("用例总数", summary.total)
    metric_columns[1].metric("通过", summary.passed)
    metric_columns[2].metric("失败", summary.failed)
    metric_columns[3].metric("跳过", summary.skipped)

    st.caption(f"运行 ID：{summary.id}")
    st.caption(f"目标站点：{summary.target_url}")
    st.caption(f"开始时间：{format_timestamp(summary.started_at)}")
    st.caption(f"结束时间：{format_timestamp(summary.finished_at)}")
    st.caption(f"HTML 报告：{summary.report_path or '无'}")

    cases_by_id = {case.id: case for case in database.list_test_cases()}
    results = database.get_results_for_run(selected_id)
    rows: list[dict[str, object]] = []
    failed_results = []
    for result in results:
        case = cases_by_id.get(result.test_case_id)
        if result.status == "FAIL":
            failed_results.append(result)
        rows.append(
            {
                "用例 ID": result.test_case_id,
                "用例名称": case.name if case else "（用例已删除）",
                "模块": case.module if case else "-",
                "状态": status_text(result.status),
                "执行时间": format_timestamp(result.executed_at),
                "耗时": format_duration(result.duration_ms),
                "错误摘要": error_summary(result.error_message) or "-",
            }
        )

    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    else:
        st.info("本次运行没有保存用例结果。")

    if failed_results:
        st.subheader("失败详情")
        for result in failed_results:
            case = cases_by_id.get(result.test_case_id)
            title = f"失败用例：{case.name if case else result.test_case_id}"
            with st.expander(title, expanded=False):
                st.markdown("**错误信息**")
                st.code(result.error_message or "（无错误文本）", language=None)
                screenshot_file = (
                    project_path(result.screenshot_path)
                    if result.screenshot_path
                    else None
                )
                if screenshot_file and screenshot_file.is_file():
                    st.image(
                        str(screenshot_file),
                        caption=f"失败截图：{result.screenshot_path}",
                    )
                else:
                    st.info("没有可用的失败截图。")
    elif rows:
        st.success("本次运行没有失败用例。")


def _render_comparison(
    database: DatabaseManager,
    summaries: dict[str, RunSummary],
    runs: list[RunSummary],
) -> None:
    if len(runs) < 2:
        st.info("至少需要两个测试批次才能进行对比。")
        return

    left, right = st.columns(2)
    with left:
        base_id = st.selectbox(
            "基线批次（较早）",
            options=[run.id for run in runs],
            index=1,
            format_func=lambda run_id: run_label(summaries[run_id]),
            key="report_compare_base",
        )
    with right:
        target_id = st.selectbox(
            "当前批次（较新）",
            options=[run.id for run in runs],
            index=0,
            format_func=lambda run_id: run_label(summaries[run_id]),
            key="report_compare_target",
        )

    if base_id == target_id:
        st.warning("请选择不同的两个批次进行对比。")

    comparisons = database.compare_runs(base_id, target_id)
    if not comparisons:
        st.info("这两个批次没有可对比的用例结果。")
        return

    base_run = summaries[base_id]
    target_run = summaries[target_id]
    st.caption(
        f"基线：{run_label(base_run)}；当前：{run_label(target_run)}"
    )
    st.dataframe(
        pd.DataFrame(_comparison_rows(comparisons)),
        hide_index=True,
    )
    changed = sum(
        1 for comparison in comparisons if comparison.status_a != comparison.status_b
    )
    st.caption(f"共对比 {len(comparisons)} 条用例，其中 {changed} 条状态发生变化。")


def _render_report_file(
    summaries: dict[str, RunSummary],
    runs: list[RunSummary],
) -> None:
    selected_id = st.selectbox(
        "选择测试运行",
        options=[run.id for run in runs],
        format_func=lambda run_id: run_label(summaries[run_id]),
        key="report_file_run",
    )
    summary = summaries[selected_id]
    if not summary.report_path:
        st.info("该批次没有记录 HTML 报告路径。")
        return

    report_file = project_path(summary.report_path)
    if not report_file.is_file():
        st.warning(f"没有找到 HTML 报告文件：{summary.report_path}")
        return
    try:
        report_file.resolve().relative_to(settings.REPORTS_DIR.resolve())
    except ValueError:
        st.error("报告文件路径不在项目 reports 目录内，已拒绝加载。")
        return

    normalized_path = summary.report_path.replace("\\", "/")
    if not normalized_path.startswith("reports/archive/"):
        st.warning(
            "该批次没有单独归档的 HTML 报告，当前文件可能已被后续运行覆盖。"
        )

    st.caption(f"报告路径：{summary.report_path}")
    st.caption(f"文件大小：{report_file.stat().st_size / 1024:.1f} KB")
    report_bytes = report_file.read_bytes()
    st.download_button(
        "下载 HTML 测试报告",
        data=report_bytes,
        file_name=f"WebTest-{summary.id[:8]}.html",
        mime="text/html",
        key=f"download_report_{summary.id}",
    )

    preview = st.checkbox(
        "在页面内预览 HTML 报告",
        key=f"preview_report_{summary.id}",
    )
    if not preview:
        return
    if len(report_bytes) > 5 * 1024 * 1024:
        st.warning("报告文件超过 5 MB，已跳过页面内预览。请下载后查看。")
        return
    st.iframe(report_file, height=1_000)


def render() -> None:
    st.title("📈 Test Reports")
    st.caption("查看历史测试运行、失败原因、失败截图，并比较不同批次的用例结果。")

    database = DatabaseManager()
    runs = database.list_run_summaries(limit=500)
    if not runs:
        st.info("还没有测试运行记录。请先到 Run Tests 执行测试。")
        return

    summaries = {run.id: run for run in runs}
    detail_tab, compare_tab, report_tab = st.tabs(
        ["运行详情", "批次对比", "HTML 报告"]
    )
    with detail_tab:
        _render_run_detail(database, summaries, runs)
    with compare_tab:
        _render_comparison(database, summaries, runs)
    with report_tab:
        _render_report_file(summaries, runs)
