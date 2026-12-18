"""首页页面对象和首页自动化测试。"""

from core.browser_manager import BrowserManager
from pages.home_page import HomePage


def test_homepage_loads(browser: BrowserManager) -> None:
    """首页能够正常打开，返回 HTTP 200，并且页面标题正确。"""
    home_page = HomePage(browser)
    response = home_page.open()

    assert response is not None
    assert response.status == 200
    assert home_page.is_loaded()

    title = home_page.get_title()
    assert "Practice Software Testing" in title
    assert "Toolshop" in title


def test_homepage_key_elements_are_visible(browser: BrowserManager) -> None:
    """首页应显示搜索框、登录入口和商品列表。"""
    home_page = HomePage(browser)
    home_page.open()

    assert home_page.is_search_visible()
    assert home_page.is_sign_in_visible()
    assert home_page.product_count() > 0
