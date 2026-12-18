"""购物车功能的自动化测试。"""

from decimal import Decimal

import pytest
from playwright.sync_api import expect

from config import settings
from core.browser_manager import BrowserManager
from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage


def _parse_price(text: str) -> Decimal:
    """把页面中的价格文本转换为 Decimal。"""
    return Decimal(text.strip().replace("$", "").replace(",", ""))


def _format_price(amount: Decimal) -> str:
    """把 Decimal 金额格式化为页面显示的美元文本。"""
    return f"${amount.quantize(Decimal('0.01')):,.2f}"


@pytest.fixture
def cart_with_one_product(
    browser: BrowserManager,
) -> tuple[str, CartPage]:
    """打开首页第一个商品，加入购物车后进入购物车页面。"""
    home_page = HomePage(browser)
    home_page.open()

    product_page = ProductPage(browser, home_page.first_product_path())
    product_page.open()
    assert product_page.wait_until_ready()
    product_name = product_page.get_name()
    product_page.add_to_cart()

    cart_page = CartPage(browser)
    cart_page.open()
    assert cart_page.wait_until_ready()
    return product_name, cart_page


def test_cart_add_product_and_total_price(
    cart_with_one_product: tuple[str, CartPage],
) -> None:
    """购物车应显示正确商品和数量，并在数量变化后正确计算总价。"""
    product_name, cart_page = cart_with_one_product

    assert cart_page.item_count() == 1
    assert cart_page.item_names() == [product_name]
    assert cart_page.quantities() == [1]
    assert cart_page.cart_quantity() == 1

    unit_price = _parse_price(cart_page.unit_prices()[0])
    cart_page.set_quantity(0, 2)

    expected_total = _format_price(unit_price * 2)
    expect(
        cart_page.browser.page.locator(CartPage.LINE_PRICE)
    ).to_have_text(expected_total, timeout=settings.DEFAULT_TIMEOUT_MS)
    expect(
        cart_page.browser.page.locator(CartPage.CART_TOTAL)
    ).to_have_text(expected_total, timeout=settings.DEFAULT_TIMEOUT_MS)

    assert cart_page.quantities() == [2]
    assert cart_page.cart_quantity() == 2
    assert cart_page.line_prices() == [expected_total]
    assert cart_page.cart_total() == expected_total


def test_cart_remove_product(
    cart_with_one_product: tuple[str, CartPage],
) -> None:
    """删除商品后购物车应为空。"""
    _, cart_page = cart_with_one_product

    assert cart_page.item_count() == 1
    cart_page.remove_item(0)

    assert cart_page.has_empty_message()
    assert cart_page.item_count() == 0
