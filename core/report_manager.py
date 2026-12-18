"""pytest-html 测试报告与失败截图管理。"""

from __future__ import annotations

import base64
import re
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any

from pytest_html import extras

from config import settings
from core.browser_manager import BrowserManager

REPORT_TITLE = f"{settings.PROJECT_NAME} - Test Report"


def build_summary_html(started_at: datetime | None = None) -> str:
    """生成包含项目、目标站点和测试开始/结束时间的摘要 HTML。"""
    finished_at = datetime.now().astimezone()
    started = started_at.astimezone() if started_at else finished_at

    start_text = started.strftime("%Y-%m-%d %H:%M:%S %z")
    end_text = finished_at.strftime("%Y-%m-%d %H:%M:%S %z")

    return (
        "<p>"
        f"<strong>Project:</strong> {escape(settings.PROJECT_NAME)}<br>"
        f"<strong>Target site:</strong> {escape(settings.BASE_URL)}<br>"
        f"<strong>Start time:</strong> {escape(start_text)}<br>"
        f"<strong>End time:</strong> {escape(end_text)}"
        "</p>"
    )


def _safe_filename_part(value: str) -> str:
    """清理测试名称，生成适用于 Windows 文件名的部分。"""
    cleaned = re.sub(r"[^\w.-]+", "_", value, flags=re.UNICODE).strip("._")
    return cleaned or "test"


def _relative_project_path(path: Path) -> str:
    """优先返回相对项目根目录的 POSIX 路径。"""
    try:
        return path.relative_to(settings.PROJECT_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def attach_failure_screenshot(
    report: Any,
    browser: BrowserManager,
    test_name: str,
) -> Path:
    """保存失败截图，并把截图路径和图片附加到 pytest-html 报告。"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{_safe_filename_part(test_name)}_{timestamp}.png"
    screenshot_path = settings.SCREENSHOTS_DIR / filename
    browser.save_screenshot(screenshot_path)

    relative_path = _relative_project_path(screenshot_path)
    report.sections.append(("Failure screenshot path", relative_path))

    # pytest-html 的 image extra 需要 base64 内容才能嵌入自包含报告。
    image_content = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")
    report_extras = list(getattr(report, "extras", []) or [])
    report_extras.append(
        extras.image(
            image_content,
            name=f"Failure screenshot: {filename}",
        )
    )
    report.extras = report_extras
    return screenshot_path
