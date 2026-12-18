"""界面本地设置文件读写与校验测试。"""

import json
from pathlib import Path

import pytest

from config import user_settings
from config.user_settings import (
    UserSettings,
    load_user_settings,
    save_user_settings,
)


@pytest.fixture
def settings_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """将界面设置文件重定向到临时目录。"""
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(user_settings, "USER_SETTINGS_PATH", path)
    return path


def test_missing_settings_file_returns_defaults(settings_path: Path) -> None:
    """设置文件不存在时应使用环境默认值。"""
    assert not settings_path.exists()
    assert load_user_settings() == UserSettings.defaults()


def test_settings_roundtrip(settings_path: Path) -> None:
    """保存后的设置应被完整读回。"""
    value = UserSettings(
        base_url="https://example.test/",
        headless=False,
        timeout_ms=12_000,
    )
    save_user_settings(value)

    assert settings_path.is_file()
    assert load_user_settings() == value
    raw = json.loads(settings_path.read_text(encoding="utf-8"))
    assert raw == {
        "base_url": "https://example.test/",
        "headless": False,
        "timeout_ms": 12_000,
    }
    temporary_path = settings_path.with_name(f"{settings_path.name}.tmp")
    assert not temporary_path.exists()


def test_invalid_settings_are_rejected(settings_path: Path) -> None:
    """非法 URL、类型和超时值应被拒绝且不写入文件。"""
    invalid_values = [
        UserSettings("ftp://example.test/", True, 5_000),
        UserSettings("not a url", True, 5_000),
        UserSettings("https://example.test/", "yes", 5_000),
        UserSettings("https://example.test/", True, 999),
        UserSettings("https://example.test/", True, 600_001),
        UserSettings("https://example.test/", True, "12000"),
        UserSettings(123, True, 5_000),
    ]
    for value in invalid_values:
        with pytest.raises(ValueError):
            save_user_settings(value)
    assert not settings_path.exists()


def test_invalid_settings_file_falls_back_to_defaults(
    settings_path: Path,
) -> None:
    """损坏 JSON 或非法字段应回退到环境默认值。"""
    defaults = UserSettings.defaults()

    settings_path.write_text("{broken json", encoding="utf-8")
    assert load_user_settings() == defaults

    settings_path.write_text(
        json.dumps(
            {
                "base_url": "https://example.test/",
                "headless": "false",
                "timeout_ms": 12_000,
            }
        ),
        encoding="utf-8",
    )
    assert load_user_settings() == defaults

    settings_path.write_text(
        json.dumps(
            {
                "base_url": "https://example.test/",
                "headless": True,
                "timeout_ms": 2,
            }
        ),
        encoding="utf-8",
    )
    assert load_user_settings() == defaults
