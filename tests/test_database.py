"""SQLite 数据层的自动化测试。"""

from pathlib import Path

import pytest

from database.db_manager import DatabaseManager, DatabaseManagerError


@pytest.fixture
def database(tmp_path: Path) -> DatabaseManager:
    """每个测试使用独立的临时 SQLite 数据库。"""
    return DatabaseManager(tmp_path / "test_webtest.db")


def test_database_starts_empty(database: DatabaseManager) -> None:
    """新建数据库应包含空表，可以立即查询。"""
    assert database.db_path.exists()
    assert database.list_test_cases() == []
    assert database.list_runs() == []
    assert database.list_run_summaries() == []


def test_test_case_crud(database: DatabaseManager) -> None:
    """测试用例应支持新增、查询、更新和删除。"""
    case_id = database.add_test_case(
        name="登录成功",
        module="登录",
        description="使用正确的演示账号登录",
        steps="1. 打开登录页\n2. 输入正确账号\n3. 点击登录",
        expected_result="跳转到账户页面",
        pytest_nodeid="tests/test_demo.py::test_login_success",
    )

    case = database.get_test_case(case_id)
    assert case is not None
    assert case.id == case_id
    assert case.name == "登录成功"
    assert case.status == "SKIP"
    assert case.actual_result == ""
    assert (
        database.get_test_case_by_nodeid("tests/test_demo.py::test_login_success")
        == case
    )
    assert database.list_test_cases() == [case]
    assert database.list_test_cases(module="登录") == [case]
    assert database.list_test_cases(module="购物车") == []

    assert database.update_test_case(
        case_id,
        name="登录成功（更新）",
        status="PASS",
        actual_result="测试通过",
    )
    updated = database.get_test_case(case_id)
    assert updated is not None
    assert updated.name == "登录成功（更新）"
    assert updated.status == "PASS"
    assert updated.actual_result == "测试通过"

    assert database.delete_test_case(case_id)
    assert database.get_test_case(case_id) is None
    assert not database.delete_test_case(case_id)


def test_delete_case_cascades_results(database: DatabaseManager) -> None:
    """删除测试用例时应同步删除该用例的历史执行结果。"""
    case_id = database.add_test_case(name="待删除用例", module="测试")
    run = database.create_run(target_url="https://example.test/")
    database.add_test_result(run.id, case_id, "PASS", 100)

    assert database.delete_test_case(case_id)
    assert database.get_results_for_run(run.id) == []
    summary = database.get_run_summary(run.id)
    assert summary is not None
    assert summary.total == 0


def test_invalid_database_inputs(database: DatabaseManager) -> None:
    """无效状态、重复节点和空名称应被拒绝。"""
    with pytest.raises(DatabaseManagerError):
        database.add_test_case(name="错误状态", module="测试", status="UNKNOWN")

    with pytest.raises(DatabaseManagerError):
        database.add_test_case(name="", module="测试")

    case_id = database.add_test_case(
        name="用例 A",
        module="测试",
        pytest_nodeid="tests/test_demo.py::test_a",
    )
    with pytest.raises(DatabaseManagerError):
        database.update_test_case(case_id, status="UNKNOWN")
    with pytest.raises(DatabaseManagerError):
        database.update_test_case(case_id)
    with pytest.raises(DatabaseManagerError):
        database.update_test_case(case_id, unknown_field="x")
    with pytest.raises(DatabaseManagerError):
        database.add_test_case(
            name="用例 B",
            module="测试",
            pytest_nodeid="tests/test_demo.py::test_a",
        )

    run = database.create_run(target_url="https://example.test/")
    with pytest.raises(DatabaseManagerError):
        database.add_test_result(run.id, case_id, "UNKNOWN", 100)

    database.add_test_result(run.id, case_id, "PASS", 100)
    with pytest.raises(DatabaseManagerError):
        database.add_test_result(run.id, case_id, "PASS", 100)


def test_run_results_and_summary(database: DatabaseManager) -> None:
    """保存执行结果后应能查询运行汇总、错误信息和截图路径。"""
    pass_case = database.add_test_case(name="通过用例", module="测试")
    fail_case = database.add_test_case(name="失败用例", module="测试")
    skip_case = database.add_test_case(name="跳过用例", module="测试")

    run = database.create_run(
        target_url="https://example.test/",
        report_path="reports/report.html",
    )
    assert run.finished_at is None

    database.add_test_result(run.id, pass_case, "PASS", 120)
    database.add_test_result(
        run.id,
        fail_case,
        "FAIL",
        250,
        error_message="AssertionError: boom",
        screenshot_path="screenshots/failure.png",
    )
    database.add_test_result(run.id, skip_case, "SKIP", 10)
    assert database.finish_run(run.id)

    finished_run = database.get_run(run.id)
    assert finished_run is not None
    assert finished_run.finished_at is not None
    assert finished_run.report_path == "reports/report.html"
    assert database.list_runs()[0].id == run.id
    summaries = database.list_run_summaries()
    assert len(summaries) == 1
    assert summaries[0].id == run.id
    assert summaries[0].total == 3

    results = database.get_results_for_run(run.id)
    assert len(results) == 3
    assert results[1].status == "FAIL"
    assert results[1].error_message == "AssertionError: boom"
    assert results[1].screenshot_path == "screenshots/failure.png"

    summary = database.get_run_summary(run.id)
    assert summary is not None
    assert summary.total == 3
    assert summary.passed == 1
    assert summary.failed == 1
    assert summary.skipped == 1
    assert summary.report_path == "reports/report.html"

    pass_case_after = database.get_test_case(pass_case)
    fail_case_after = database.get_test_case(fail_case)
    assert pass_case_after is not None
    assert pass_case_after.status == "PASS"
    assert pass_case_after.actual_result == "测试通过"
    assert fail_case_after is not None
    assert fail_case_after.status == "FAIL"
    assert fail_case_after.actual_result == "测试失败"

    assert database.update_run_report_path(
        run.id,
        "reports/archive/example.html",
    )
    archived_run = database.get_run(run.id)
    assert archived_run is not None
    assert archived_run.report_path == "reports/archive/example.html"


def test_compare_runs(database: DatabaseManager) -> None:
    """应能比较两次测试运行中同一用例的状态和耗时。"""
    case_a = database.add_test_case(name="用例 A", module="测试")
    case_b = database.add_test_case(name="用例 B", module="测试")
    case_c = database.add_test_case(name="用例 C", module="测试")

    run_a = database.create_run(
        target_url="https://example.test/",
        started_at="2026-12-18T10:00:00+08:00",
    )
    run_b = database.create_run(
        target_url="https://example.test/",
        started_at="2026-12-18T11:00:00+08:00",
    )

    database.add_test_result(run_a.id, case_a, "PASS", 100)
    database.add_test_result(run_a.id, case_b, "FAIL", 200)
    database.add_test_result(run_b.id, case_a, "FAIL", 150)
    database.add_test_result(run_b.id, case_b, "PASS", 250)
    database.add_test_result(run_b.id, case_c, "SKIP", 0)

    comparisons = database.compare_runs(run_a.id, run_b.id)
    by_case_id = {item.test_case_id: item for item in comparisons}

    assert len(comparisons) == 3
    assert by_case_id[case_a].status_a == "PASS"
    assert by_case_id[case_a].status_b == "FAIL"
    assert by_case_id[case_a].duration_a_ms == 100
    assert by_case_id[case_a].duration_b_ms == 150
    assert by_case_id[case_b].status_a == "FAIL"
    assert by_case_id[case_b].status_b == "PASS"
    assert by_case_id[case_c].status_a is None
    assert by_case_id[case_c].status_b == "SKIP"
