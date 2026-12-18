"""Practice Software Testing 商品详情页的页面对象。"""

from __future__ import annotations

from core.browser_manager import BrowserManager, BrowserManagerError
from pages.base_page import BasePage


class ProductPage(BasePage):
    """商品详情页。

    商品 ID 位于 URL 中，因此页面路径由调用方在创建对象时传入。
    """

    PRODUCT_NAME = '[data-test="product-name"]'
    ADD_TO_CART_BUTTON = '[data-test="add-to-cart"]'
    CART_LINK = 'a[aria-label="cart"]'

    def __init__(
        self,
        browser: BrowserManager,
        product_path: str,
        base_url: str | None = None,
    ) -> None:
        super().__init__(browser=browser, base_url=base_url)
        self.PATH = product_path.lstrip("/")

    def wait_until_ready(self, timeout_ms: int | None = None) -> bool:
        """等待商品详情页的加入购物车按钮可见。"""
        return self.browser.is_visible(
            self.ADD_TO_CART_BUTTON,
            timeout_ms=timeout_ms,
        )

    def get_name(self) -> str:
        """返回商品名称。"""
        return self.browser.get_text(self.PRODUCT_NAME).strip()

    def add_to_cart(self) -> None:
        """将当前商品加入购物车，并等待购物车入口出现。"""
        self.browser.click(self.ADD_TO_CART_BUTTON)
        if not self.browser.is_visible(self.CART_LINK):
            raise BrowserManagerError("添加商品后未找到购物车入口")
