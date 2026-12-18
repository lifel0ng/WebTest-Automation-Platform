"""pytest 测试执行器和错误处理测试。"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from core import test_runner as test_runner_module
from core.test_runner import (
    MODULES_BY_KEY,
    TEST_MODULES,
    TestRunner,
    TestRunnerError,
)


class FakeStdout:
    """模拟 pytest 子进程的标准输出流。"""

    def __init__(self, lines: list[str]) -> None:
        self._lines = lines
        self.closed = False

    def __iter__(self) -> Iterator[str]:
        return iter(self._lines)

    def close(self) -> None:
        self.closed = True


class FakeProcess:
    """模拟 subprocess.Popen 返回的进程对象。"""

    def __init__(self, lines: list[str], return_code: int = 0) -> None:
        self.stdout = FakeStdout(lines)
        self._return_code = return_code
        self.returncode: int | None = None
        self.killed = False

    def wait(self) -> int:
        if self.returncode is None:
            self.returncode = self._return_code
        return self.returncode

    def poll(self) -> int | None:
        return self.returncode

    def kill(self) -> None:
        self.killed = True
        self.returncode = -9


@pytest.fixture
def runner(tmp_path: Path) -> TestRunner:
    """创建包含占位测试文件的临时测试项目。"""
    for module in TEST_MODULES:
        target = tmp_path / module.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# placeholder\n", encoding="utf-8")
    return TestRunner(project_root=tmp_path, python_executable="python-test")


def test_module_catalog_contains_expected_modules() -> None:
    """测试模块映射应包含六个可用模块和唯一标识。"""
    assert {module.key for module in TEST_MODULES} == {
        "homepage",
        "login",
        "search",
        "cart",
        "browser_manager",
        "database",
    }
    assert len(MODULES_BY_KEY) == len(TEST_MODULES)
    assert all(module.path.startswith("tests/") for module in TEST_MODULES)


def test_build_command_uses_selected_files(runner: TestRunner) -> None:
    """build_command 应按选择顺序生成 pytest 命令。"""
    command = runner.build_command(["homepage", "database"])
    assert command == [
        "python-test",
        "-m",
        "pytest",
        "tests/test_homepage.py",
        "tests/test_database.py",
        "-v",
    ]


def test_build_command_rejects_invalid_inputs(tmp_path: Path) -> None:
    """空模块、未知模块和缺失文件应抛出 TestRunnerError。"""
    runner = TestRunner(project_root=tmp_path, python_executable="python-test")
    with pytest.raises(TestRunnerError, match="至少选择一个"):
        runner.build_command([])
    with pytest.raises(TestRunnerError, match="未知测试模块"):
        runner.build_command(["unknown"])
    with pytest.raises(TestRunnerError, match="测试文件不存在"):
        runner.build_command(["database"])


def test_run_passes_environment_and_streams_output(
    runner: TestRunner,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """run 应传入运行参数并通过回调实时回传非空日志行。"""
    process = FakeProcess(["line one\n", "\n", "line two\n"])
    captured: dict[str, object] = {}

    def fake_popen(command, **kwargs):
        captured["command"] = list(command)
        captured["kwargs"] = kwargs
        return process

    monkeypatch.setattr(test_runner_module.subprocess, "Popen", fake_popen)
    output: list[str] = []
    result = runner.run(
        ["database"],
        target_url="https://example.test/",
        headless=False,
        timeout_ms=1_500,
        on_output=output.append,
    )

    assert result.return_code == 0
    assert len(result.run_id) == 32
    assert result.command == captured["command"]
    assert output == ["line one", "line two"]
    assert process.stdout.closed
    assert not process.killed

    kwargs = captured["kwargs"]
    assert kwargs["cwd"] == runner.project_root
    environment = kwargs["env"]
    assert environment["WEBTEST_RUN_ID"] == result.run_id
    assert environment["WEBTEST_BASE_URL"] == "https://example.test/"
    assert environment["WEBTEST_HEADLESS"] == "false"
    assert environment["WEBTEST_TIMEOUT_MS"] == "1500"


def test_run_rejects_invalid_url_and_timeout(
    runner: TestRunner,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """目标 URL 和超时参数不合法时不应启动子进程。"""

    def unexpected_popen(*args, **kwargs):
        raise AssertionError("Popen should not be called")

    monkeypatch.setattr(
        test_runner_module.subprocess,
        "Popen",
        unexpected_popen,
    )
    with pytest.raises(TestRunnerError, match="目标 URL"):
        runner.run(["database"], "ftp://example.test/", True, 1_500)
    with pytest.raises(TestRunnerError, match="超时时间"):
        runner.run(["database"], "https://example.test/", True, 500)
    with pytest.raises(TestRunnerError, match="必须是整数"):
        runner.run(["database"], "https://example.test/", True, "bad")


def test_run_wraps_process_start_error(
    runner: TestRunner,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """子进程启动失败时应转换为 TestRunnerError。"""

    def failing_popen(*args, **kwargs):
        raise OSError("cannot start process")

    monkeypatch.setattr(test_runner_module.subprocess, "Popen", failing_popen)
    with pytest.raises(TestRunnerError, match="启动 pytest 子进程失败"):
        runner.run(["database"], "https://example.test/", True, 1_500)


def test_run_kills_process_when_output_callback_fails(
    runner: TestRunner,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """输出回调异常时应关闭流并终止子进程。"""
    process = FakeProcess(["line\n"])
    monkeypatch.setattr(
        test_runner_module.subprocess,
        "Popen",
        lambda *args, **kwargs: process,
    )

    def failing_callback(line: str) -> None:
        raise RuntimeError("callback exploded")

    with pytest.raises(RuntimeError, match="callback exploded"):
        runner.run(
            ["database"],
            "https://example.test/",
            True,
            1_500,
            on_output=failing_callback,
        )
    assert process.killed
    assert process.stdout.closed
