"""Dashboard 概览页面。"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.ui_helpers import format_timestamp, pass_rate, status_text
from database import DatabaseManager
from database.models import TestCase


def _render_case_status(cases: list[TestCase]) -> None:
    if not cases:
        st.info("还没有测试用例。测试运行会自动登记用例，也可以在 Test Cases 中手动新增。")
        return

    rows = [
        {
            "状态": status_text(status),
            "数量": sum(1 for case in cases if case.status == status),
        }
        for status in ("PASS", "FAIL", "SKIP")
    ]
    rows = [row for row in rows if row["数量"]]
    if rows:
        st.bar_chart(pd.DataFrame(rows), x="状态", y="数量")

    status_columns = st.columns(3)
    for column, status in zip(status_columns, ("PASS", "FAIL", "SKIP")):
        count = sum(1 for case in cases if case.status == status)
        column.metric(status_text(status), count)


def render() -> None:
    st.title("📊 Dashboard")
    st.caption("测试用例、测试批次和最近执行结果的总体概览。")

    database = DatabaseManager()
    cases = database.list_test_cases()
    runs = database.list_run_summaries(limit=1_000)
    latest = runs[0] if runs else None

    metric_columns = st.columns(4)
    metric_columns[0].metric("测试用例", len(cases))
    metric_columns[1].metric("测试批次", len(runs))
    metric_columns[2].metric(
        "最近通过率",
        f"{pass_rate(latest):.0%}" if latest else "-",
    )
    metric_columns[3].metric(
        "最近失败数",
        latest.failed if latest else "-",
    )

    if latest is None:
        st.info("还没有测试运行记录。请前往 Run Tests 执行第一组测试。")
    else:
        if latest.failed:
            st.warning(
                f"最近一次运行包含 {latest.failed} 条失败用例，详情请前往 Test Reports。"
            )
        else:
            st.success(f"最近一次运行全部通过：{latest.passed}/{latest.total}。")

        left, right = st.columns([2, 1], gap="large")
        with left:
            st.subheader("最近运行通过率")
            recent_runs = list(reversed(runs[:10]))
            chart_rows = [
                {
                    "批次": format_timestamp(run.started_at)[5:16],
                    "通过率(%)": round(pass_rate(run) * 100, 1),
                }
                for run in recent_runs
            ]
            st.line_chart(
                pd.DataFrame(chart_rows),
                x="批次",
                y="通过率(%)",
            )
            st.caption("显示最近 10 次测试运行的通过率；批次标签使用运行开始时间。")

        with right:
            st.subheader("最近一次运行")
            st.write(
                f"**{latest.passed} 通过 · {latest.failed} 失败 · {latest.skipped} 跳过**"
            )
            st.caption(f"开始时间：{format_timestamp(latest.started_at)}")
            st.caption(f"结束时间：{format_timestamp(latest.finished_at)}")
            st.caption(f"目标站点：{latest.target_url}")
            st.caption(f"用例总数：{latest.total}")
            if latest.report_path:
                st.caption(f"报告：{latest.report_path}")

        st.subheader("最近测试运行")
        recent_table = [
            {
                "开始时间": format_timestamp(run.started_at),
                "总数": run.total,
                "通过": run.passed,
                "失败": run.failed,
                "跳过": run.skipped,
                "通过率": f"{pass_rate(run):.0%}",
                "运行 ID": run.id[:8],
            }
            for run in runs[:10]
        ]
        st.dataframe(pd.DataFrame(recent_table), hide_index=True)
        st.caption("显示最近 10 条测试运行记录。")

    st.subheader("测试用例状态")
    _render_case_status(cases)
