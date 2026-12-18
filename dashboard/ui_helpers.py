"""Streamlit 界面共用的格式化、路径和提示辅助函数。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import streamlit as st

from config import settings
from database.models import RunSummary

STATUS_LABELS = {"PASS": "通过", "FAIL": "失败", "SKIP": "跳过"}
STATUS_ICONS = {"PASS": "✅", "FAIL": "❌", "SKIP": "⏭️"}


def format_timestamp(value: str | None) -> str:
    """把 ISO 时间字符串格式化为适合界面显示的时间。"""
    if not value:
        return "-"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return value
    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def format_duration(duration_ms: int | None) -> str:
    """格式化毫秒耗时。"""
    if duration_ms is None:
        return "-"
    if duration_ms < 1000:
        return f"{duration_ms} ms"
    return f"{duration_ms / 1000:.2f} s"


def status_text(status: str | None) -> str:
    """把状态码转换为带图标的界面文本。"""
    if not status:
        return "-"
    icon = STATUS_ICONS.get(status, "")
    label = STATUS_LABELS.get(status, status)
    return f"{icon} {label}"


def pass_rate(run: RunSummary) -> float:
    """计算测试运行的通过率，总数为 0 时返回 0。"""
    return run.passed / run.total if run.total else 0.0


def run_label(run: RunSummary) -> str:
    """生成测试运行下拉选项的显示文本。"""
    started = format_timestamp(run.started_at)
    return f"{started} | {run.passed}/{run.total} 通过 | {run.id[:8]}"


def project_path(value: str | Path) -> Path:
    """把数据库中的相对路径解析为项目内的绝对路径。"""
    path = Path(value)
    if path.is_absolute():
        return path
    return settings.PROJECT_ROOT / path


def truncate_text(value: str, limit: int = 120) -> str:
    """压缩空白并截断过长文本。"""
    text = " ".join(value.split())
    if len(text) <= limit:
        return text
    return f"{text[:limit - 3]}..."


def error_summary(error_message: str, limit: int = 120) -> str:
    """从 pytest 失败文本中提取简短错误摘要。"""
    if not error_message:
        return ""
    lines = [line.strip() for line in error_message.splitlines() if line.strip()]
    if not lines:
        return ""
    assertion_lines = [line[2:].strip() for line in lines if line.startswith("E ")]
    summary = assertion_lines[-1] if assertion_lines else lines[-1]
    return truncate_text(summary, limit)


def set_flash(level: str, message: str) -> None:
    """设置跨 rerun 的一次性提示消息。"""
    st.session_state["flash"] = (level, message)


def show_flash() -> None:
    """显示并清除当前的一次性提示消息。"""
    flash = st.session_state.pop("flash", None)
    if not flash:
        return
    level, message = flash
    renderer = getattr(st, level, st.info)
    renderer(message)
