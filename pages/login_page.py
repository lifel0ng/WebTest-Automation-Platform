"""Practice Software Testing 登录页的页面对象。"""

from __future__ import annotations

from core.browser_manager import BrowserManager
from pages.base_page import BasePage


class LoginPage(BasePage):
    """登录页，封装邮箱、密码输入和登录提交。"""

    PATH = "auth/login"
    EMAIL_INPUT = "#email"
    PASSWORD_INPUT = "#password"
    SUBMIT_BUTTON = "input[type='submit']"
    ERROR_MESSAGE = ".alert"

    def __init__(
        self,
        browser: BrowserManager,
        base_url: str | None = None,
    ) -> None:
        super().__init__(browser=browser, base_url=base_url)

    def wait_until_ready(self, timeout_ms: int | None = None) -> bool:
        """等待登录表单中的邮箱输入框出现并变为可见。"""
        return self.browser.is_visible(
            self.EMAIL_INPUT,
            timeout_ms=timeout_ms,
        )

    def login(self, email: str, password: str) -> None:
        """填写邮箱和密码，并点击登录按钮。

        空字符串会被写入对应输入框，用于验证空用户名或空密码时的提示信息。
        """
        self.browser.fill(self.EMAIL_INPUT, email)
        self.browser.fill(self.PASSWORD_INPUT, password)
        self.browser.click(self.SUBMIT_BUTTON)

    def get_error_messages(self, timeout_ms: int | None = None) -> list[str]:
        """等待登录错误提示出现，并返回所有提示文本。"""
        self.browser.is_visible(self.ERROR_MESSAGE, timeout_ms=timeout_ms)
        return [
            text.strip()
            for text in self.browser.page.locator(
                self.ERROR_MESSAGE
            ).all_inner_texts()
        ]
