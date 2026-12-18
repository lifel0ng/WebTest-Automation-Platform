"""SQLite 数据访问层，负责测试用例、测试运行和执行结果。"""

from __future__ import annotations

import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from config import settings
from database.models import (
    RunSummary,
    TestCase,
    TestComparison,
    TestResult,
    TestRun,
)

VALID_STATUSES = {"PASS", "FAIL", "SKIP"}
STATUS_ACTUAL_RESULT = {
    "PASS": "测试通过",
    "FAIL": "测试失败",
    "SKIP": "测试跳过",
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS test_cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    module TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    steps TEXT NOT NULL DEFAULT '',
    expected_result TEXT NOT NULL DEFAULT '',
    actual_result TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'SKIP'
        CHECK (status IN ('PASS', 'FAIL', 'SKIP')),
    created_at TEXT NOT NULL,
    pytest_nodeid TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS test_runs (
    id TEXT PRIMARY KEY,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    target_url TEXT NOT NULL,
    report_path TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS test_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL
        REFERENCES test_runs(id) ON DELETE CASCADE,
    test_case_id INTEGER NOT NULL
        REFERENCES test_cases(id) ON DELETE CASCADE,
    executed_at TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('PASS', 'FAIL', 'SKIP')),
    duration_ms INTEGER NOT NULL DEFAULT 0
        CHECK (duration_ms >= 0),
    error_message TEXT NOT NULL DEFAULT '',
    screenshot_path TEXT NOT NULL DEFAULT '',
    UNIQUE (run_id, test_case_id)
);

CREATE INDEX IF NOT EXISTS idx_test_results_run_id
    ON test_results(run_id);

CREATE INDEX IF NOT EXISTS idx_test_results_test_case_id
    ON test_results(test_case_id);
"""

_RUN_SUMMARY_SELECT = """
SELECT
    r.id,
    r.started_at,
    r.finished_at,
    r.target_url,
    r.report_path,
    COUNT(res.id) AS total,
    COALESCE(SUM(CASE WHEN res.status = 'PASS' THEN 1 ELSE 0 END), 0) AS passed,
    COALESCE(SUM(CASE WHEN res.status = 'FAIL' THEN 1 ELSE 0 END), 0) AS failed,
    COALESCE(SUM(CASE WHEN res.status = 'SKIP' THEN 1 ELSE 0 END), 0) AS skipped
FROM test_runs AS r
LEFT JOIN test_results AS res ON res.run_id = r.id
"""


class DatabaseManagerError(RuntimeError):
    """数据库初始化或读写失败时抛出的异常。"""


class DatabaseManager:
    """管理 SQLite 中的测试用例、测试运行和测试结果。

    测试用例删除时会同时删除该用例的历史执行结果，以保持引用完整性。
    测试用例的 ``actual_result`` 和 ``status`` 保存的是最近一次执行结果。
    """

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = (
            Path(db_path) if db_path is not None else settings.DATABASE_PATH
        )
        self.initialize()

    def initialize(self) -> None:
        """创建数据库文件、表结构和索引，可重复调用。"""
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise DatabaseManagerError(
                f"创建数据库目录失败: {self.db_path.parent}"
            ) from exc

        with self._connection() as connection:
            connection.executescript(SCHEMA)

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        """提供一个自动提交或回滚的 SQLite 连接。"""
        connection: sqlite3.Connection | None = None
        try:
            connection = sqlite3.connect(str(self.db_path))
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
            connection.commit()
        except sqlite3.Error as exc:
            if connection is not None:
                connection.rollback()
            raise DatabaseManagerError(f"数据库操作失败: {exc}") from exc
        except Exception:
            if connection is not None:
                connection.rollback()
            raise
        finally:
            if connection is not None:
                connection.close()

    @staticmethod
    def _now_iso() -> str:
        return datetime.now().astimezone().isoformat(timespec="microseconds")

    @staticmethod
    def _validate_status(status: str) -> None:
        if status not in VALID_STATUSES:
            raise DatabaseManagerError(
                f"无效的测试状态: {status}，只允许 PASS、FAIL 或 SKIP"
            )

    @staticmethod
    def _row_to_test_case(row: sqlite3.Row) -> TestCase:
        return TestCase(**dict(row))

    @staticmethod
    def _row_to_test_run(row: sqlite3.Row) -> TestRun:
        return TestRun(**dict(row))

    @staticmethod
    def _row_to_test_result(row: sqlite3.Row) -> TestResult:
        return TestResult(**dict(row))

    @staticmethod
    def _row_to_run_summary(row: sqlite3.Row) -> RunSummary:
        return RunSummary(**dict(row))

    # ------------------------------------------------------------------
    # 测试用例
    # ------------------------------------------------------------------
    def add_test_case(
        self,
        name: str,
        module: str,
        description: str = "",
        steps: str = "",
        expected_result: str = "",
        status: str = "SKIP",
        actual_result: str = "",
        pytest_nodeid: str | None = None,
        created_at: str | None = None,
    ) -> int:
        """添加一条测试用例并返回数据库 ID。"""
        self._validate_status(status)
        name = name.strip()
        module = module.strip()
        if not name:
            raise DatabaseManagerError("测试用例名称不能为空")
        if not module:
            raise DatabaseManagerError("测试用例功能模块不能为空")

        timestamp = created_at or self._now_iso()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO test_cases (
                    name, module, description, steps, expected_result,
                    actual_result, status, created_at, pytest_nodeid
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    module,
                    description,
                    steps,
                    expected_result,
                    actual_result,
                    status,
                    timestamp,
                    pytest_nodeid,
                ),
            )
            return int(cursor.lastrowid)

    def get_test_case(self, test_case_id: int) -> TestCase | None:
        """按数据库 ID 查询测试用例。"""
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM test_cases WHERE id = ?",
                (test_case_id,),
            ).fetchone()
        return self._row_to_test_case(row) if row is not None else None

    def get_test_case_by_nodeid(self, pytest_nodeid: str) -> TestCase | None:
        """按 pytest nodeid 查询自动登记的测试用例。"""
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM test_cases WHERE pytest_nodeid = ?",
                (pytest_nodeid,),
            ).fetchone()
        return self._row_to_test_case(row) if row is not None else None

    def list_test_cases(self, module: str | None = None) -> list[TestCase]:
        """查询测试用例列表，可按功能模块过滤。"""
        query = "SELECT * FROM test_cases"
        params: list[Any] = []
        if module:
            query += " WHERE module = ?"
            params.append(module)
        query += " ORDER BY id"

        with self._connection() as connection:
            rows = connection.execute(query, params).fetchall()
        return [self._row_to_test_case(row) for row in rows]

    def update_test_case(self, test_case_id: int, **fields: Any) -> bool:
        """更新测试用例的指定字段，返回是否更新了记录。"""
        allowed_fields = {
            "name",
            "module",
            "description",
            "steps",
            "expected_result",
            "actual_result",
            "status",
            "pytest_nodeid",
        }
        unknown_fields = set(fields) - allowed_fields
        if unknown_fields:
            raise DatabaseManagerError(
                f"不支持的测试用例字段: {', '.join(sorted(unknown_fields))}"
            )
        if not fields:
            raise DatabaseManagerError("没有提供要更新的测试用例字段")
        if "status" in fields:
            self._validate_status(fields["status"])
        if "name" in fields and not str(fields["name"]).strip():
            raise DatabaseManagerError("测试用例名称不能为空")
        if "module" in fields and not str(fields["module"]).strip():
            raise DatabaseManagerError("测试用例功能模块不能为空")

        assignments = ", ".join(f"{name} = ?" for name in fields)
        values = list(fields.values()) + [test_case_id]
        with self._connection() as connection:
            cursor = connection.execute(
                f"UPDATE test_cases SET {assignments} WHERE id = ?",
                values,
            )
            return cursor.rowcount > 0

    def delete_test_case(self, test_case_id: int) -> bool:
        """删除测试用例及其历史执行结果，返回是否删除了记录。"""
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM test_cases WHERE id = ?",
                (test_case_id,),
            )
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # 测试运行
    # ------------------------------------------------------------------
    def create_run(
        self,
        target_url: str | None = None,
        report_path: str = "",
        run_id: str | None = None,
        started_at: str | None = None,
    ) -> TestRun:
        """创建一次测试运行记录并返回该运行对象。"""
        run_id = run_id or uuid.uuid4().hex
        started = started_at or self._now_iso()
        target = target_url or settings.BASE_URL

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO test_runs (
                    id, started_at, finished_at, target_url, report_path
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (run_id, started, None, target, report_path),
            )

        return TestRun(
            id=run_id,
            started_at=started,
            finished_at=None,
            target_url=target,
            report_path=report_path,
        )

    def finish_run(
        self,
        run_id: str,
        finished_at: str | None = None,
    ) -> bool:
        """标记测试运行结束，返回是否更新了记录。"""
        finished = finished_at or self._now_iso()
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE test_runs SET finished_at = ? WHERE id = ?",
                (finished, run_id),
            )
            return cursor.rowcount > 0

    def update_run_report_path(self, run_id: str, report_path: str) -> bool:
        """更新测试运行的 HTML 报告路径，返回是否更新了记录。"""
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE test_runs SET report_path = ? WHERE id = ?",
                (report_path, run_id),
            )
            return cursor.rowcount > 0

    def get_run(self, run_id: str) -> TestRun | None:
        """按运行 ID 查询测试运行。"""
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM test_runs WHERE id = ?",
                (run_id,),
            ).fetchone()
        return self._row_to_test_run(row) if row is not None else None

    def list_runs(self, limit: int = 50) -> list[TestRun]:
        """按时间倒序查询测试运行。"""
        limit = max(1, int(limit))
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM test_runs
                ORDER BY started_at DESC, id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._row_to_test_run(row) for row in rows]

    def list_run_summaries(self, limit: int = 50) -> list[RunSummary]:
        """按时间倒序查询测试运行汇总，用于历史列表。"""
        limit = max(1, int(limit))
        with self._connection() as connection:
            rows = connection.execute(
                f"""
                {_RUN_SUMMARY_SELECT}
                GROUP BY r.id
                ORDER BY r.started_at DESC, r.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._row_to_run_summary(row) for row in rows]

    def get_run_summary(self, run_id: str) -> RunSummary | None:
        """查询单次测试运行的统计汇总。"""
        with self._connection() as connection:
            row = connection.execute(
                f"""
                {_RUN_SUMMARY_SELECT}
                WHERE r.id = ?
                GROUP BY r.id
                """,
                (run_id,),
            ).fetchone()
        return self._row_to_run_summary(row) if row is not None else None

    # ------------------------------------------------------------------
    # 测试结果
    # ------------------------------------------------------------------
    def add_test_result(
        self,
        run_id: str,
        test_case_id: int,
        status: str,
        duration_ms: int,
        error_message: str = "",
        screenshot_path: str = "",
        executed_at: str | None = None,
    ) -> int:
        """保存一条测试结果，并更新对应测试用例的最新状态。"""
        self._validate_status(status)
        duration = int(duration_ms)
        if duration < 0:
            raise DatabaseManagerError("测试耗时不能为负数")

        executed = executed_at or self._now_iso()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO test_results (
                    run_id, test_case_id, executed_at, status,
                    duration_ms, error_message, screenshot_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    test_case_id,
                    executed,
                    status,
                    duration,
                    error_message,
                    screenshot_path,
                ),
            )
            connection.execute(
                """
                UPDATE test_cases
                SET status = ?, actual_result = ?
                WHERE id = ?
                """,
                (
                    status,
                    STATUS_ACTUAL_RESULT[status],
                    test_case_id,
                ),
            )
            return int(cursor.lastrowid)

    def get_results_for_run(self, run_id: str) -> list[TestResult]:
        """查询某次测试运行的全部用例结果。"""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM test_results
                WHERE run_id = ?
                ORDER BY id
                """,
                (run_id,),
            ).fetchall()
        return [self._row_to_test_result(row) for row in rows]

    def compare_runs(
        self,
        run_a_id: str,
        run_b_id: str,
    ) -> list[TestComparison]:
        """比较两次测试运行中每个测试用例的状态和耗时。"""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    tc.id AS test_case_id,
                    tc.name AS test_case_name,
                    ra.status AS status_a,
                    rb.status AS status_b,
                    ra.duration_ms AS duration_a_ms,
                    rb.duration_ms AS duration_b_ms
                FROM test_cases AS tc
                LEFT JOIN test_results AS ra
                    ON ra.test_case_id = tc.id AND ra.run_id = ?
                LEFT JOIN test_results AS rb
                    ON rb.test_case_id = tc.id AND rb.run_id = ?
                WHERE ra.id IS NOT NULL OR rb.id IS NOT NULL
                ORDER BY tc.id
                """,
                (run_a_id, run_b_id),
            ).fetchall()
        return [
            TestComparison(
                test_case_id=row["test_case_id"],
                test_case_name=row["test_case_name"],
                status_a=row["status_a"],
                status_b=row["status_b"],
                duration_a_ms=row["duration_a_ms"],
                duration_b_ms=row["duration_b_ms"],
            )
            for row in rows
        ]
