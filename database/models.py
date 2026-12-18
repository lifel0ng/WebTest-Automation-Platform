"""数据库数据模型。"""

from dataclasses import dataclass


@dataclass(slots=True)
class TestCase:
    """测试用例定义及其最近一次执行状态。"""

    id: int
    name: str
    module: str
    description: str
    steps: str
    expected_result: str
    actual_result: str
    status: str
    created_at: str
    pytest_nodeid: str | None = None


@dataclass(slots=True)
class TestRun:
    """一次完整测试运行的元数据。"""

    id: str
    started_at: str
    finished_at: str | None
    target_url: str
    report_path: str


@dataclass(slots=True)
class TestResult:
    """单条测试用例在某次测试运行中的执行结果。"""

    id: int
    run_id: str
    test_case_id: int
    executed_at: str
    status: str
    duration_ms: int
    error_message: str
    screenshot_path: str


@dataclass(slots=True)
class RunSummary:
    """用于历史列表和仪表盘展示的测试运行汇总。"""

    id: str
    started_at: str
    finished_at: str | None
    target_url: str
    report_path: str
    total: int
    passed: int
    failed: int
    skipped: int


@dataclass(slots=True)
class TestComparison:
    """两次测试运行中同一测试用例的结果对比。"""

    test_case_id: int
    test_case_name: str
    status_a: str | None
    status_b: str | None
    duration_a_ms: int | None
    duration_b_ms: int | None
