"""pytest 测试执行器，供 Streamlit Run Tests 页面调用。"""

from __future__ import annotations

import os
import subprocess
import sys
import time
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from config import settings


class TestRunnerError(RuntimeError):
    """测试执行参数或启动过程出错时抛出的异常。"""

    __test__ = False


@dataclass(frozen=True, slots=True)
class TestModule:
    """可执行的 pytest 测试模块。"""

    key: str
    label: str
    path: str


@dataclass(slots=True)
class RunResult:
    """一次 pytest 子进程执行的结果。"""

    run_id: str
    return_code: int
    duration_ms: int
    command: list[str]


TEST_MODULES: tuple[TestModule, ...] = (
    TestModule("homepage", "首页", "tests/test_homepage.py"),
    TestModule("login", "登录", "tests/test_login.py"),
    TestModule("search", "搜索", "tests/test_search.py"),
    TestModule("cart", "购物车", "tests/test_cart.py"),
    TestModule("browser_manager", "浏览器基础", "tests/test_browser_manager.py"),
    TestModule("database", "数据库", "tests/test_database.py"),
)

MODULES_BY_KEY = {module.key: module for module in TEST_MODULES}

MIN_TIMEOUT_MS = 1_000
MAX_TIMEOUT_MS = 600_000


class TestRunner:
    """在子进程中执行 pytest，并通过回调实时返回控制台输出。"""

    __test__ = False

    def __init__(
        self,
        project_root: Path | None = None,
        python_executable: str | None = None,
    ) -> None:
        self.project_root = Path(project_root or settings.PROJECT_ROOT)
        self.python_executable = python_executable or sys.executable

    def build_command(self, module_keys: Sequence[str]) -> list[str]:
        """根据测试模块标识生成 pytest 命令。"""
        if not module_keys:
            raise TestRunnerError("至少选择一个测试模块")

        test_files: list[str] = []
        for key in module_keys:
            module = MODULES_BY_KEY.get(key)
            if module is None:
                raise TestRunnerError(f"未知测试模块: {key}")
            if not (self.project_root / module.path).is_file():
                raise TestRunnerError(f"测试文件不存在: {module.path}")
            test_files.append(module.path)

        return [
            self.python_executable,
            "-m",
            "pytest",
            *test_files,
            "-v",
        ]

    def run(
        self,
        module_keys: Sequence[str],
        target_url: str,
        headless: bool,
        timeout_ms: int,
        on_output: Callable[[str], None] | None = None,
    ) -> RunResult:
        """执行测试并返回运行 ID、退出码和耗时。"""
        command = self.build_command(module_keys)
        if not isinstance(target_url, str):
            raise TestRunnerError("目标 URL 必须是字符串")
        target_url = target_url.strip()
        parsed_url = urlparse(target_url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise TestRunnerError("目标 URL 必须是有效的 http:// 或 https:// 地址")
        try:
            timeout_value = int(timeout_ms)
        except (TypeError, ValueError) as exc:
            raise TestRunnerError("测试超时时间必须是整数") from exc
        if not MIN_TIMEOUT_MS <= timeout_value <= MAX_TIMEOUT_MS:
            raise TestRunnerError(
                f"超时时间必须在 {MIN_TIMEOUT_MS} 到 {MAX_TIMEOUT_MS} 毫秒之间"
            )

        run_id = uuid.uuid4().hex
        environment = os.environ.copy()
        environment.update(
            {
                "WEBTEST_RUN_ID": run_id,
                "WEBTEST_BASE_URL": target_url,
                "WEBTEST_HEADLESS": "true" if headless else "false",
                "WEBTEST_TIMEOUT_MS": str(timeout_value),
                "PYTHONUTF8": "1",
                "PYTHONIOENCODING": "utf-8",
            }
        )

        started = time.perf_counter()
        try:
            process = subprocess.Popen(
                command,
                cwd=self.project_root,
                env=environment,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, ValueError) as exc:
            raise TestRunnerError(f"启动 pytest 子进程失败: {exc}") from exc

        return_code = 1
        try:
            if process.stdout is not None:
                for raw_line in process.stdout:
                    line = raw_line.rstrip()
                    if line and on_output is not None:
                        on_output(line)
                return_code = process.wait()
        finally:
            if process.stdout is not None:
                process.stdout.close()
            if process.poll() is None:
                process.kill()
                process.wait()

        duration_ms = int(round((time.perf_counter() - started) * 1000))
        return RunResult(
            run_id=run_id,
            return_code=return_code,
            duration_ms=duration_ms,
            command=command,
        )
