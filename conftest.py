"""项目级 pytest 钩子：HTML 测试报告和失败截图。"""

from __future__ import annotations

from datetime import datetime

import pytest

from core import report_manager

_SESSION_STARTED_AT: datetime | None = None


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session) -> None:
    """记录测试会话开始时间。"""
    global _SESSION_STARTED_AT
    _SESSION_STARTED_AT = datetime.now().astimezone()


def pytest_html_report_title(report) -> None:
    """设置 pytest-html 生成的报告标题。"""
    report.title = report_manager.REPORT_TITLE


def pytest_html_results_summary(prefix, summary, postfix, session) -> None:
    """在报告摘要中加入项目名称、目标站点和测试时间。"""
    prefix.append(report_manager.build_summary_html(_SESSION_STARTED_AT))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """测试失败时自动保存浏览器截图并附加到测试报告。"""
    outcome = yield
    report = outcome.get_result()

    if report.when not in {"setup", "call"} or not report.failed:
        return

    # browser 夹具会把它设置到测试节点上；这里同时兼容直接请求 browser 的情况。
    browser = getattr(item, "_webtest_browser", None)
    if browser is None:
        browser = item.funcargs.get("browser")
    if browser is None:
        return

    try:
        report_manager.attach_failure_screenshot(report, browser, item.name)
    except Exception as exc:
        # 截图失败不能覆盖原始测试失败原因。
        report.sections.append(("Failure screenshot error", str(exc)))
