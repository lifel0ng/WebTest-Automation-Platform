"""HTML 报告辅助函数测试。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path

from config import settings
from core import report_manager


def test_summary_contains_project_site_and_times() -> None:
    """报告摘要应包含项目、站点和开始/结束时间。"""
    started = datetime(
        2026,
        12,
        18,
        10,
        0,
        0,
        tzinfo=timezone(timedelta(hours=8)),
    )
    summary = report_manager.build_summary_html(started)

    assert report_manager.REPORT_TITLE == (
        f"{settings.PROJECT_NAME} - Test Report"
    )
    assert "<strong>Project:</strong>" in summary
    assert settings.PROJECT_NAME in summary
    assert settings.BASE_URL in summary
    assert "Start time:" in summary
    assert "End time:" in summary
    assert "2026-12-18 10:00:00 +0800" in summary


def test_relative_project_path() -> None:
    """项目内路径应返回相对 POSIX 路径，项目外路径保持绝对形式。"""
    inside = settings.PROJECT_ROOT / "reports" / "archive" / "run.html"
    assert report_manager.relative_project_path(inside) == (
        "reports/archive/run.html"
    )
    outside = settings.PROJECT_ROOT.parent / "outside-report.html"
    assert report_manager.relative_project_path(outside) == outside.as_posix()


def test_attach_failure_screenshot_adds_section_and_image(
    monkeypatch,
    tmp_path: Path,
) -> None:
    """失败截图应保存文件，并把路径和图片附加到 pytest 报告。"""
    screenshot_dir = tmp_path / "screenshots"
    monkeypatch.setattr(
        report_manager.settings,
        "SCREENSHOTS_DIR",
        screenshot_dir,
    )

    class FakeBrowser:
        def save_screenshot(self, path, full_page=True):
            target = Path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"\x89PNG\r\n\x1a\nfake-png")
            return target

    class FakeReport:
        def __init__(self) -> None:
            self.sections = []
            self.extras = []

    report = FakeReport()
    screenshot_path = report_manager.attach_failure_screenshot(
        report,
        FakeBrowser(),
        "tests/test_demo.py::test_failure",
    )

    assert screenshot_path.is_file()
    assert screenshot_path.parent == screenshot_dir
    assert report.sections[-1][0] == "Failure screenshot path"
    assert len(report.extras) == 1
    assert report.extras[0]["format_type"] == "image"
    assert report.extras[0]["name"].startswith("Failure screenshot: ")
