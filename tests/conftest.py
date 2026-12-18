"""pytest 共享测试夹具。"""

from collections.abc import Iterator

import pytest

from config import settings
from core.browser_manager import BrowserManager


@pytest.fixture
def browser(request: pytest.FixtureRequest) -> Iterator[BrowserManager]:
    """为每个测试提供独立的 Chromium 浏览器实例。

    测试结束后自动关闭浏览器，避免页面内容和登录状态在测试之间互相影响。
    """
    with BrowserManager(
        headless=settings.HEADLESS,
        timeout_ms=settings.DEFAULT_TIMEOUT_MS,
    ) as browser_manager:
        # 项目级 pytest 钩子会在测试失败时通过该属性读取浏览器并截图。
        request.node._webtest_browser = browser_manager
        yield browser_manager


@pytest.fixture(scope="session")
def login_credentials() -> tuple[str, str]:
    """提供登录测试所需的演示账号。

    凭据从环境变量或本地 .env 文件读取。如果尚未配置，依赖有效账号的
    测试会被跳过，而不是在代码中写入硬编码的密码。
    """
    email = settings.TEST_USER_EMAIL
    password = settings.TEST_USER_PASSWORD
    if not email or not password:
        pytest.skip(
            "登录测试需要配置 WEBTEST_USER_EMAIL 和 WEBTEST_USER_PASSWORD，"
            "请参考 .env.example 创建本地 .env 文件。"
        )
    return email, password
