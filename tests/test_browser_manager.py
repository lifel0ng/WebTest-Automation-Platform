"""浏览器管理模块的 pytest 冒烟测试。"""

from pathlib import Path

import pytest

from core.browser_manager import BrowserManager, BrowserManagerError

SMOKE_PAGE_URI = (
    Path(__file__).parent / "fixtures" / "smoke_page.html"
).resolve().as_uri()
SAUCE_DEMO_URL = "https://www.saucedemo.com/"


def test_local_page_checks(browser: BrowserManager) -> None:
    """浏览器能打开本地页面并执行标题、文本和可见性检查。"""
    browser.open_page(SMOKE_PAGE_URI)

    assert browser.get_title() == "WebTest Smoke Page"
    assert browser.is_page_loaded()
    assert browser.has_text("WebTest Smoke Page")
    assert browser.is_visible("#name")
    assert not browser.is_visible("#hidden-message", timeout_ms=300)
    assert not browser.has_text("This text does not exist", timeout_ms=300)


def test_local_page_interactions(browser: BrowserManager) -> None:
    """浏览器能输入文本、点击按钮并提交表单。"""
    browser.open_page(SMOKE_PAGE_URI)

    browser.fill("#name", "QA")
    browser.click("#greet")
    assert browser.has_text("Hello, QA")
    assert browser.get_text("#result") == "Hello, QA"

    browser.submit_form("#demo-form")
    assert browser.has_text("Form submitted")
    assert browser.get_text("#form-status") == "Form submitted"


def test_missing_element_raises_clear_error(browser: BrowserManager) -> None:
    """点击不存在的元素时应抛出包含明确上下文的 BrowserManagerError。"""
    browser.set_timeout(300)

    with pytest.raises(BrowserManagerError, match="点击元素失败"):
        browser.click("#does-not-exist")


def test_public_practice_site_loads(browser: BrowserManager) -> None:
    """Chromium 能访问公开练习网站并识别页面标题和登录按钮。"""
    response = browser.open_page(SAUCE_DEMO_URL)

    assert response is not None
    assert response.status == 200
    assert browser.get_title() == "Swag Labs"
    assert browser.is_visible("#login-button")
