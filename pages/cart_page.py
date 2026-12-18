"""Practice Software Testing 购物车页面的页面对象。"""

from __future__ import annotations

from core.browser_manager import BrowserManager
from pages.base_page import BasePage


class CartPage(BasePage):
    """购物车页面，封装数量、单价、小计、总价和删除操作。"""

    PATH = "checkout"
    PRODUCT_TITLE = '[data-test="product-title"]'
    PRODUCT_QUANTITY = '[data-test="product-quantity"]'
    PRODUCT_PRICE = '[data-test="product-price"]'
    LINE_PRICE = '[data-test="line-price"]'
    CART_QUANTITY = '[data-test="cart-quantity"]'
    CART_TOTAL = '[data-test="cart-total"]'
    REMOVE_BUTTON = "a.btn.btn-danger"
    EMPTY_MESSAGE = "The cart is empty. Nothing to display."

    def wait_until_ready(self, timeout_ms: int | None = None) -> bool:
        """等待购物车中出现商品行。"""
        return self.browser.is_visible(
            self.PRODUCT_TITLE,
            timeout_ms=timeout_ms,
        )

    def item_count(self) -> int:
        """返回购物车中的商品行数量。"""
        return self.browser.page.locator(self.PRODUCT_TITLE).count()

    def item_names(self) -> list[str]:
        """返回购物车中的商品名称列表。"""
        return [
            name.strip()
            for name in self.browser.page.locator(
                self.PRODUCT_TITLE
            ).all_inner_texts()
        ]

    def quantities(self) -> list[int]:
        """返回每个商品行数量输入框中的数量。"""
        values = self.browser.page.locator(
            self.PRODUCT_QUANTITY
        ).evaluate_all("els => els.map(el => el.value)")
        return [int(value) for value in values]

    def unit_prices(self) -> list[str]:
        """返回每个商品行显示的单价文本。"""
        return [
            price.strip()
            for price in self.browser.page.locator(
                self.PRODUCT_PRICE
            ).all_inner_texts()
        ]

    def line_prices(self) -> list[str]:
        """返回每个商品行显示的行小计文本。"""
        return [
            price.strip()
            for price in self.browser.page.locator(
                self.LINE_PRICE
            ).all_inner_texts()
        ]

    def cart_quantity(self) -> int:
        """返回购物车显示的商品总数量。"""
        return int(self.browser.get_text(self.CART_QUANTITY).strip())

    def cart_total(self) -> str:
        """返回购物车总价文本。"""
        return self.browser.get_text(self.CART_TOTAL).strip()

    def set_quantity(self, index: int, quantity: int) -> None:
        """修改指定商品行的数量，并按回车应用更改。"""
        quantity_field = self.browser.page.locator(
            self.PRODUCT_QUANTITY
        ).nth(index)
        quantity_field.fill(str(quantity))
        quantity_field.press("Enter")

    def remove_item(self, index: int = 0) -> None:
        """点击指定商品行的删除按钮。"""
        self.browser.page.locator(self.REMOVE_BUTTON).nth(index).click()

    def has_empty_message(self, timeout_ms: int | None = None) -> bool:
        """检查是否显示空购物车提示。"""
        return self.browser.has_text(
            self.EMPTY_MESSAGE,
            timeout_ms=timeout_ms,
        )
