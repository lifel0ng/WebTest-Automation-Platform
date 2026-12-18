"""Practice Software Testing 首页的页面对象。"""

from __future__ import annotations

from core.browser_manager import BrowserManager, BrowserManagerError
from pages.base_page import BasePage


class HomePage(BasePage):
    """Toolshop 首页，提供搜索框、登录入口和商品列表。"""

    PATH = ""
    SEARCH_INPUT = "#search-query"
    SIGN_IN_LINK = 'a[href="/auth/login"]'
    PRODUCT_LINK = "a[href^='/product/']"

    def __init__(
        self,
        browser: BrowserManager,
        base_url: str | None = None,
    ) -> None:
        super().__init__(browser=browser, base_url=base_url)

    def is_search_visible(self, timeout_ms: int | None = None) -> bool:
        """检查商品搜索框是否可见。"""
        return self.browser.is_visible(
            self.SEARCH_INPUT,
            timeout_ms=timeout_ms,
        )

    def is_sign_in_visible(self, timeout_ms: int | None = None) -> bool:
        """检查顶部导航中的登录入口是否可见。"""
        return self.browser.is_visible(
            self.SIGN_IN_LINK,
            timeout_ms=timeout_ms,
        )

    def product_count(self, timeout_ms: int | None = None) -> int:
        """等待商品列表渲染，并返回页面上的商品链接数量。"""
        # 先等待至少一个商品链接出现，避免 Angular 页面尚未渲染完成时统计为 0。
        self.browser.is_visible(self.PRODUCT_LINK, timeout_ms=timeout_ms)
        return self.browser.page.locator(self.PRODUCT_LINK).count()

    def first_product_path(self) -> str:
        """返回首页第一个商品详情页的相对路径。"""
        if not self.browser.is_visible(self.PRODUCT_LINK):
            raise BrowserManagerError("首页商品列表未加载，无法获取商品链接")

        href = self.browser.page.locator(
            self.PRODUCT_LINK
        ).first.get_attribute("href")
        if not href:
            raise BrowserManagerError("首页商品链接缺少 href 属性")
        return href
