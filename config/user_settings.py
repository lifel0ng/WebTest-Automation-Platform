"""Streamlit 界面使用的本地运行默认设置。"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from urllib.parse import urlparse

from config import settings

USER_SETTINGS_PATH = settings.DATA_DIR / "user_settings.json"
MIN_TIMEOUT_MS = 1_000
MAX_TIMEOUT_MS = 600_000


@dataclass(slots=True)
class UserSettings:
    """界面发起测试时使用的默认参数。"""

    base_url: str
    headless: bool
    timeout_ms: int

    @classmethod
    def defaults(cls) -> "UserSettings":
        """返回来自环境变量或项目默认值的设置。"""
        return cls(
            base_url=settings.BASE_URL,
            headless=settings.HEADLESS,
            timeout_ms=settings.DEFAULT_TIMEOUT_MS,
        )


def validate_user_settings(value: UserSettings) -> UserSettings:
    """校验界面设置，不合法时抛出 ValueError。"""
    if not isinstance(value.base_url, str):
        raise ValueError("目标 URL 必须是字符串")
    parsed_url = urlparse(value.base_url.strip())
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise ValueError("目标 URL 必须是有效的 http:// 或 https:// 地址")
    if not isinstance(value.headless, bool):
        raise ValueError("无头模式必须是布尔值")
    if isinstance(value.timeout_ms, bool) or not isinstance(value.timeout_ms, int):
        raise ValueError("超时时间必须是整数")
    if not MIN_TIMEOUT_MS <= value.timeout_ms <= MAX_TIMEOUT_MS:
        raise ValueError(
            f"超时时间必须在 {MIN_TIMEOUT_MS} 到 {MAX_TIMEOUT_MS} 毫秒之间"
        )
    return value


def load_user_settings() -> UserSettings:
    """读取本地设置；文件不存在或内容无效时返回默认设置。"""
    defaults = UserSettings.defaults()
    if not USER_SETTINGS_PATH.exists():
        return defaults

    try:
        raw = json.loads(USER_SETTINGS_PATH.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return defaults
        timeout_value = raw.get("timeout_ms", defaults.timeout_ms)
        loaded = UserSettings(
            base_url=str(raw.get("base_url", defaults.base_url)),
            headless=raw.get("headless", defaults.headless),
            timeout_ms=int(timeout_value),
        )
        return validate_user_settings(loaded)
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return defaults


def save_user_settings(value: UserSettings) -> None:
    """校验并以临时文件替换方式保存本地界面设置。"""
    validate_user_settings(value)
    USER_SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(asdict(value), ensure_ascii=False, indent=2) + "\n"
    temporary_path = USER_SETTINGS_PATH.with_name(
        f"{USER_SETTINGS_PATH.name}.tmp"
    )
    try:
        temporary_path.write_text(content, encoding="utf-8")
        temporary_path.replace(USER_SETTINGS_PATH)
    finally:
        temporary_path.unlink(missing_ok=True)
