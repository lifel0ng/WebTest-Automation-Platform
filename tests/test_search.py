"""搜索功能的自动化测试。"""

from playwright.sync_api import expect

from config import settings
from core.browser_manager import BrowserManager
from pages.search_page import SearchPage

SEARCH_TERM = "Pliers"
NO_RESULTS_TERM = "zzzz-no-such-product-zzzz"


def test_search_returns_matching_products(browser: BrowserManager) -> None:
    """搜索 Pliers 应返回匹配的商品结果。"""
    search_page = SearchPage(browser)
    search_page.open()
    assert search_page.wait_until_ready()

    search_page.search(SEARCH_TERM)

    # 使用 expect 自动重试，等待前端异步完成结果列表更新。
    expect(
        browser.page.locator(SearchPage.RESULT_NAME)
    ).to_have_count(4, timeout=settings.DEFAULT_TIMEOUT_MS)

    result_names = search_page.result_names()
    assert "Combination Pliers" in result_names
    assert all("pliers" in name.lower() for name in result_names)


def test_search_without_matches_shows_message(
    browser: BrowserManager,
) -> None:
    """搜索不到商品时应显示无结果提示，且不显示商品卡片。"""
    search_page = SearchPage(browser)
    search_page.open()
    assert search_page.wait_until_ready()

    search_page.search(NO_RESULTS_TERM)

    assert search_page.has_no_results_message()
    assert search_page.result_count() == 0
    assert browser.current_url == settings.BASE_URL
