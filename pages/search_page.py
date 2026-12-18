"""Practice Software Testing 搜索结果页面对象。"""

from __future__ import annotations

from pages.home_page import HomePage


class SearchPage(HomePage):
    """搜索结果状态下的 Toolshop 页面。

    搜索结果展示在首页 URL 下，因此继承 HomePage 以复用搜索输入框和
    首页的页面基础能力。
    """

    PATH = ""
    SEARCH_BUTTON = '[data-test="search-submit"]'
    RESULT_NAME = 'h5[data-test="product-name"]'
    NO_RESULTS_MESSAGE = "No products found"

    def wait_until_ready(self, timeout_ms: int | None = None) -> bool:
        """等待搜索框和初始商品列表都加载完成。

        如果首页初始商品请求尚未完成就提交搜索，后到达的初始列表响应
        可能覆盖搜索结果，造成偶发失败。
        """
        if not self.browser.is_visible(
            self.SEARCH_INPUT,
            timeout_ms=timeout_ms,
        ):
            return False
        return self.browser.is_visible(
            self.PRODUCT_LINK,
            timeout_ms=timeout_ms,
        )

    def search(self, query: str) -> None:
        """在搜索框输入关键词并点击搜索按钮。"""
        self.browser.fill(self.SEARCH_INPUT, query)
        self.browser.click(self.SEARCH_BUTTON)

    def result_names(self) -> list[str]:
        """返回当前页面所有搜索结果的商品名称。"""
        return [
            name.strip()
            for name in self.browser.page.locator(
                self.RESULT_NAME
            ).all_inner_texts()
        ]

    def result_count(self) -> int:
        """返回当前页面搜索结果的商品数量。"""
        return self.browser.page.locator(self.RESULT_NAME).count()

    def has_no_results_message(
        self,
        timeout_ms: int | None = None,
    ) -> bool:
        """检查是否显示无搜索结果提示。"""
        return self.browser.has_text(
            self.NO_RESULTS_MESSAGE,
            timeout_ms=timeout_ms,
        )
