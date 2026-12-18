"""页面对象基类。

BasePage 负责保存浏览器管理器和基础 URL，并封装所有页面都会用到的
打开页面、读取标题和检查加载状态等通用操作。
"""

from __future__ import annotations

from urllib.parse import urljoin

from playwright.sync_api import Response

from config import settings
from core.browser_manager import BrowserManager


class BasePage:
    """所有页面对象的基类，子类通过 PATH 指定相对页面路径。"""

    PATH = ""

    def __init__(
        self,
        browser: BrowserManager,
        base_url: str | None = None,
    ) -> None:
        """初始化页面对象。

        参数:
            browser: 已经或即将启动的 BrowserManager。
            base_url: 可选的基础 URL；未传入时使用 config.settings.BASE_URL。
        """
        self.browser = browser
        self.base_url = (base_url or settings.BASE_URL).rstrip("/") + "/"

    @property
    def url(self) -> str:
        """返回当前页面对象对应的完整 URL。"""
        return urljoin(self.base_url, self.PATH)

    def open(self) -> Response | None:
        """打开当前页面对象对应的 URL。"""
        return self.browser.open_page(self.url)

    def get_title(self) -> str:
        """返回当前页面标题。"""
        return self.browser.get_title()

    def is_loaded(self) -> bool:
        """检查当前页面是否已经达到可交互状态。"""
        return self.browser.is_page_loaded()

    def wait_until_loaded(self, timeout_ms: int | None = None) -> None:
        """等待页面 load 事件完成。"""
        self.browser.wait_until_loaded(timeout_ms=timeout_ms)
