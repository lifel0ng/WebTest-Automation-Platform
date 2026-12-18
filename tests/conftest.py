"""pytest 共享测试夹具。"""

from collections.abc import Iterator

import pytest

from config import settings
from core.browser_manager import BrowserManager


@pytest.fixture
def browser() -> Iterator[BrowserManager]:
    """为每个测试提供独立的 Chromium 浏览器实例。

    测试结束后自动关闭浏览器，避免页面内容和登录状态在测试之间互相影响。
    """
    with BrowserManager(
        headless=settings.HEADLESS,
        timeout_ms=settings.DEFAULT_TIMEOUT_MS,
    ) as browser_manager:
        yield browser_manager
