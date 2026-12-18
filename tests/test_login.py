"""登录功能的自动化测试。"""

from urllib.parse import urljoin

from config import settings
from core.browser_manager import BrowserManager
from pages.login_page import LoginPage

LOGIN_URL = urljoin(settings.BASE_URL, "auth/login")
ACCOUNT_URL = urljoin(settings.BASE_URL, "account")


def test_login_with_valid_credentials(
    browser: BrowserManager,
    login_credentials: tuple[str, str],
) -> None:
    """正确的演示账号可以登录，并显示账户页面内容。"""
    email, password = login_credentials
    login_page = LoginPage(browser)
    login_page.open()
    assert login_page.wait_until_ready()

    login_page.login(email, password)

    assert browser.has_text("My account")


def test_login_redirects_to_account_page(
    browser: BrowserManager,
    login_credentials: tuple[str, str],
) -> None:
    """登录成功后应跳转到账户页面。"""
    email, password = login_credentials
    login_page = LoginPage(browser)
    login_page.open()
    assert login_page.wait_until_ready()

    login_page.login(email, password)

    assert browser.has_text(
        "Here you can manage your profile, favorites and orders."
    )
    assert browser.current_url == ACCOUNT_URL
    assert "Overview" in browser.get_title()


def test_login_with_wrong_password_is_rejected(
    browser: BrowserManager,
    login_credentials: tuple[str, str],
) -> None:
    """错误密码应被拒绝，并显示明确的错误提示。"""
    email, _ = login_credentials
    login_page = LoginPage(browser)
    login_page.open()
    assert login_page.wait_until_ready()

    login_page.login(email, "incorrect-password")

    assert "Invalid email or password" in login_page.get_error_messages()
    assert browser.current_url == LOGIN_URL


def test_login_with_empty_email_shows_error(browser: BrowserManager) -> None:
    """空用户名应显示邮箱必填提示，并且不离开登录页。"""
    login_page = LoginPage(browser)
    login_page.open()
    assert login_page.wait_until_ready()

    login_page.login("", "placeholder-password")

    assert "Email is required" in login_page.get_error_messages()
    assert browser.current_url == LOGIN_URL


def test_login_with_empty_password_shows_error(browser: BrowserManager) -> None:
    """空密码应显示密码必填提示，并且不离开登录页。"""
    login_page = LoginPage(browser)
    login_page.open()
    assert login_page.wait_until_ready()

    login_page.login("demo@example.com", "")

    assert "Password is required" in login_page.get_error_messages()
    assert browser.current_url == LOGIN_URL
