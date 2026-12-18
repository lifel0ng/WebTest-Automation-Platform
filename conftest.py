"""项目级 pytest 钩子：HTML 测试报告、失败截图和测试历史。"""

from __future__ import annotations

import os
import shutil
import warnings
from datetime import datetime
from pathlib import Path

import pytest

from config import settings
from core import report_manager
from database.db_manager import DatabaseManager, DatabaseManagerError

_SESSION_STARTED_AT: datetime | None = None
_HISTORY_DB: DatabaseManager | None = None
_HISTORY_RUN_ID: str | None = None
_RECORDED_TEST_NODEIDS: set[str] = set()

_MODULE_NAMES = {
    "homepage": "首页",
    "login": "登录",
    "search": "搜索",
    "cart": "购物车",
    "browser_manager": "浏览器基础",
    "database": "数据库",
    "dashboard": "界面",
    "report_manager": "报告管理",
    "test_runner": "测试执行",
    "ui_helpers": "界面工具",
    "user_settings": "界面设置",
}


def _module_name(item) -> str:
    """根据测试文件推断测试用例所属功能模块。"""
    file_part = item.nodeid.split("::", 1)[0]
    key = Path(file_part).stem.removeprefix("test_")
    return _MODULE_NAMES.get(key, key)


def _test_case_metadata(item) -> tuple[str, str, str, str, str]:
    """从 pytest 测试函数推导自动登记的用例信息。"""
    test_function = getattr(item, "obj", None) or getattr(item, "function", None)
    docstring = (getattr(test_function, "__doc__", None) or "").strip()
    name = docstring.splitlines()[0].strip() if docstring else item.name
    module = _module_name(item)
    description = docstring or f"自动化测试：{item.nodeid}"
    steps = f"由 pytest 自动执行：{item.nodeid}"
    expected_result = docstring or "所有测试断言通过"
    return name, module, description, steps, expected_result


def _get_or_create_test_case(item):
    """按 pytest nodeid 查询或创建测试用例。"""
    if _HISTORY_DB is None:
        return None

    test_case = _HISTORY_DB.get_test_case_by_nodeid(item.nodeid)
    if test_case is not None:
        return test_case

    name, module, description, steps, expected_result = _test_case_metadata(item)
    case_id = _HISTORY_DB.add_test_case(
        name=name,
        module=module,
        description=description,
        steps=steps,
        expected_result=expected_result,
        pytest_nodeid=item.nodeid,
    )
    return _HISTORY_DB.get_test_case(case_id)


def _record_history_result(item, report, screenshot_path: str = "") -> None:
    """把单条测试结果写入 SQLite。"""
    if _HISTORY_DB is None or _HISTORY_RUN_ID is None:
        return

    # setup 通过后还要执行 call 阶段，因此只记录 setup 的失败/跳过结果。
    if report.when == "setup":
        if report.outcome == "passed":
            return
    elif report.when != "call":
        return

    if item.nodeid in _RECORDED_TEST_NODEIDS:
        return

    status = {"passed": "PASS", "failed": "FAIL", "skipped": "SKIP"}.get(
        report.outcome
    )
    if status is None:
        return

    error_message = (report.longreprtext or "") if report.failed else ""
    try:
        test_case = _get_or_create_test_case(item)
        if test_case is None:
            return
        _HISTORY_DB.add_test_result(
            run_id=_HISTORY_RUN_ID,
            test_case_id=test_case.id,
            status=status,
            duration_ms=int(round(report.duration * 1000)),
            error_message=error_message,
            screenshot_path=screenshot_path,
        )
        _RECORDED_TEST_NODEIDS.add(item.nodeid)
    except DatabaseManagerError as exc:
        warnings.warn(f"记录测试历史失败: {exc}", RuntimeWarning)


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session) -> None:
    """记录报告开始时间和本次测试运行的历史记录。"""
    global _SESSION_STARTED_AT, _HISTORY_DB, _HISTORY_RUN_ID

    _SESSION_STARTED_AT = datetime.now().astimezone()
    _RECORDED_TEST_NODEIDS.clear()
    _HISTORY_DB = None
    _HISTORY_RUN_ID = None

    if getattr(session.config.option, "collectonly", False):
        return

    try:
        database = DatabaseManager()
        report_path = str(
            getattr(session.config.option, "htmlpath", "") or ""
        )
        run_id = (os.getenv("WEBTEST_RUN_ID") or "").strip() or None
        test_run = database.create_run(
            target_url=settings.BASE_URL,
            report_path=report_path,
            run_id=run_id,
        )
    except DatabaseManagerError as exc:
        warnings.warn(f"无法创建测试历史记录: {exc}", RuntimeWarning)
        return

    _HISTORY_DB = database
    _HISTORY_RUN_ID = test_run.id


def _archive_html_report(session) -> None:
    """把本次 HTML 报告复制到按运行 ID 命名的归档文件。"""
    if _HISTORY_DB is None or _HISTORY_RUN_ID is None:
        return

    html_path = getattr(session.config.option, "htmlpath", "") or ""
    if not html_path:
        return

    source = Path(html_path)
    if not source.is_absolute():
        invocation_dir = getattr(
            session.config.invocation_params,
            "dir",
            settings.PROJECT_ROOT,
        )
        source = Path(invocation_dir) / source
    if not source.is_file():
        return

    archive_dir = settings.REPORTS_DIR / "archive"
    archive_path = archive_dir / f"{_HISTORY_RUN_ID}.html"
    try:
        archive_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, archive_path)
        _HISTORY_DB.update_run_report_path(
            _HISTORY_RUN_ID,
            report_manager.relative_project_path(archive_path),
        )
    except (OSError, DatabaseManagerError) as exc:
        warnings.warn(f"归档 HTML 测试报告失败: {exc}", RuntimeWarning)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_sessionfinish(session, exitstatus) -> None:
    """报告生成后写入结束时间、归档 HTML 报告并释放运行状态。"""
    yield
    global _HISTORY_DB, _HISTORY_RUN_ID

    if _HISTORY_DB is not None and _HISTORY_RUN_ID is not None:
        try:
            _HISTORY_DB.finish_run(_HISTORY_RUN_ID)
        except DatabaseManagerError as exc:
            warnings.warn(f"无法完成测试历史记录: {exc}", RuntimeWarning)
        _archive_html_report(session)

    _HISTORY_DB = None
    _HISTORY_RUN_ID = None


def pytest_html_report_title(report) -> None:
    """设置 pytest-html 生成的报告标题。"""
    report.title = report_manager.REPORT_TITLE


def pytest_html_results_summary(prefix, summary, postfix, session) -> None:
    """在报告摘要中加入项目名称、目标站点和测试时间。"""
    prefix.append(report_manager.build_summary_html(_SESSION_STARTED_AT))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """测试失败时自动保存截图，并把每条测试结果写入历史数据库。"""
    outcome = yield
    report = outcome.get_result()

    screenshot_path_text = ""
    if report.when in {"setup", "call"} and report.failed:
        # browser 夹具会把它设置到测试节点上；这里同时兼容直接请求 browser 的情况。
        browser = getattr(item, "_webtest_browser", None)
        if browser is None:
            browser = item.funcargs.get("browser")
        if browser is not None:
            try:
                screenshot_path = report_manager.attach_failure_screenshot(
                    report,
                    browser,
                    item.name,
                )
                screenshot_path_text = report_manager.relative_project_path(
                    screenshot_path
                )
            except Exception as exc:
                # 截图失败不能覆盖原始测试失败原因。
                report.sections.append(("Failure screenshot error", str(exc)))

    _record_history_result(item, report, screenshot_path_text)
