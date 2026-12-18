"""WebTest Automation Platform 的页面对象包。"""

from .base_page import BasePage
from .home_page import HomePage
from .login_page import LoginPage
from .search_page import SearchPage

__all__ = ["BasePage", "HomePage", "LoginPage", "SearchPage"]
