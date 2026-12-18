"""浏览器管理模块的 pytest 冒烟测试。"""

from pathlib import Path

import pytest

from core.browser_manager import BrowserManager, BrowserManagerError

SMOKE_PAGE_URI = (
    Path(__file__).parent / "fixtures" / "smoke_page.html"
).resolve().as_uri()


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


def test_has_text_ignores_hidden_duplicates(browser: BrowserManager) -> None:
    """存在隐藏同名文本时，应匹配到可见文本。"""
    browser.open_page(SMOKE_PAGE_URI)

    assert browser.has_text("Duplicate status", timeout_ms=1_000)
    assert not browser.has_text("Hidden message", timeout_ms=300)


def test_screenshot_saves_png(
    browser: BrowserManager,
    tmp_path: Path,
) -> None:
    """截图方法应保存有效的 PNG 文件。"""
    browser.open_page(SMOKE_PAGE_URI)

    target = tmp_path / "smoke.png"
    result = browser.save_screenshot(target)

    assert result == target
    assert target.is_file()
    assert target.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
