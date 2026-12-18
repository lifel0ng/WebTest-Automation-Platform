"""Streamlit 界面辅助函数的格式化测试。"""

from config import settings
from dashboard.ui_helpers import (
    error_summary,
    format_duration,
    format_timestamp,
    pass_rate,
    project_path,
    run_label,
    status_text,
)
from database.models import RunSummary


def test_format_helpers() -> None:
    """时间、耗时和状态文本应正确格式化。"""
    assert (
        format_timestamp("2026-12-18T17:13:25+08:00")
        == "2026-12-18 17:13:25"
    )
    assert format_timestamp(None) == "-"
    assert format_timestamp("not-a-date") == "not-a-date"
    assert format_duration(950) == "950 ms"
    assert format_duration(1_500) == "1.50 s"
    assert format_duration(None) == "-"
    assert status_text("PASS") == "✅ 通过"
    assert status_text("FAIL") == "❌ 失败"
    assert status_text("SKIP") == "⏭️ 跳过"
    assert status_text(None) == "-"


def test_summary_and_error_helpers() -> None:
    """运行摘要、错误提取和路径解析应返回预期结果。"""
    started = "2026-12-18T17:13:25+08:00"
    run = RunSummary(
        id="abcdef1234567890",
        started_at=started,
        finished_at=started,
        target_url="https://example.test/",
        report_path="reports/archive/example.html",
        total=4,
        passed=3,
        failed=1,
        skipped=0,
    )
    assert pass_rate(run) == 0.75
    assert run_label(run) == "2026-12-18 17:13:25 | 3/4 通过 | abcdef12"
    empty_run = RunSummary(
        id="0000000000000000",
        started_at=started,
        finished_at=None,
        target_url="https://example.test/",
        report_path="",
        total=0,
        passed=0,
        failed=0,
        skipped=0,
    )
    assert pass_rate(empty_run) == 0.0

    error_message = (
        "tests/test_example.py:10: in test_example\n"
        "E   AssertionError: boom\n"
    )
    assert error_summary(error_message) == "AssertionError: boom"
    assert error_summary("") == ""
    assert error_summary("line one\nline two") == "line two"

    assert project_path("reports/archive/example.html") == (
        settings.PROJECT_ROOT / "reports" / "archive" / "example.html"
    )
