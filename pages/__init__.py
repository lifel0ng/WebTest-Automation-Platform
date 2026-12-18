"""WebTest Automation Platform 的页面对象包。"""

from .base_page import BasePage
from .cart_page import CartPage
from .home_page import HomePage
from .login_page import LoginPage
from .product_page import ProductPage
from .search_page import SearchPage

__all__ = [
    "BasePage",
    "CartPage",
    "HomePage",
    "LoginPage",
    "ProductPage",
    "SearchPage",
]
