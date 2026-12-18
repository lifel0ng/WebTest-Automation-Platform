"""基于 Playwright 的浏览器管理模块。

该模块封装 Chromium 浏览器的启动、关闭、页面交互和页面检查逻辑。
页面对象层、自动化测试和后续的测试执行器都可以复用 BrowserManager，
而不必在每个测试中重复编写 Playwright 的启动和清理代码。
"""

from __future__ import annotations

from pathlib import Path
from types import TracebackType

from playwright.sync_api import (
    Browser,
    BrowserContext,
    Error as PlaywrightError,
    Page,
    Playwright,
    Response,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

DEFAULT_TIMEOUT_MS = 10_000
"""默认的页面导航和元素操作超时时间，单位为毫秒。"""

__all__ = ["BrowserManager", "BrowserManagerError", "DEFAULT_TIMEOUT_MS"]


class BrowserManagerError(RuntimeError):
    """浏览器启动、页面操作或页面检查失败时抛出的异常。"""


class BrowserManager:
    """管理 Chromium 浏览器的启动、页面操作和关闭。

    推荐使用 ``with`` 语句，确保测试结束后浏览器一定被关闭::

        with BrowserManager(headless=True) as browser:
            browser.open_page("https://practicesoftwaretesting.com/")
            assert "Practice Software Testing" in browser.get_title()
            assert browser.is_visible("#search-query")

    也可以手动调用 ``start()`` 和 ``close()``。每个 BrowserManager 实例
    管理一个 Chromium 浏览器、一个浏览器上下文（BrowserContext）和一个页面。
    """

    def __init__(
        self,
        headless: bool = True,
        timeout_ms: int = DEFAULT_TIMEOUT_MS,
    ) -> None:
        """初始化浏览器管理器。

        参数:
            headless: 是否使用无界面模式。自动化测试默认使用 True。
            timeout_ms: 页面导航和元素操作的默认超时时间（毫秒）。
        """
        if timeout_ms <= 0:
            raise ValueError("timeout_ms 必须是大于 0 的整数")

        self._headless = headless
        self._timeout_ms = timeout_ms
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    # ------------------------------------------------------------------
    # 生命周期管理
    # ------------------------------------------------------------------
    def start(self) -> BrowserManager:
        """启动 Chromium 并创建页面，返回当前实例以支持链式调用。"""
        # 已经启动时不重复创建浏览器，保证 start() 可以安全地多次调用。
        if self._page is not None:
            return self

        try:
            self._playwright = sync_playwright().start()
            self._browser = self._playwright.chromium.launch(
                headless=self._headless
            )
            self._context = self._browser.new_context()
            self._page = self._context.new_page()
            # 统一设置默认超时，后续元素操作会自动使用这个超时时间。
            self._page.set_default_timeout(self._timeout_ms)
            self._page.set_default_navigation_timeout(self._timeout_ms)
        except PlaywrightError as exc:
            # 启动过程中任何一步失败，都要清理已经创建的资源。
            self.close()
            raise BrowserManagerError(
                "启动 Chromium 浏览器失败，请确认已经执行 "
                "`python -m playwright install chromium`。"
            ) from exc

        return self

    def close(self) -> None:
        """关闭页面、浏览器并停止 Playwright；重复调用是安全的。"""
        # 清理时即使某一步失败，也要继续释放后面的资源。
        for resource in (self._context, self._browser):
            if resource is not None:
                try:
                    resource.close()
                except PlaywrightError:
                    pass

        if self._playwright is not None:
            try:
                self._playwright.stop()
            except PlaywrightError:
                pass

        # 重置引用，保证 close() 可以重复调用，也方便排查资源状态。
        self._page = None
        self._context = None
        self._browser = None
        self._playwright = None

    def __enter__(self) -> BrowserManager:
        """进入 with 语句时自动启动浏览器。"""
        return self.start()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """离开 with 语句时自动关闭浏览器。"""
        self.close()

    # ------------------------------------------------------------------
    # 页面访问
    # ------------------------------------------------------------------
    @property
    def page(self) -> Page:
        """返回当前 Playwright Page 对象，供高级操作和测试代码使用。"""
        return self._require_page()

    @property
    def current_url(self) -> str:
        """返回当前页面的 URL。"""
        return self._require_page().url

    def open_page(self, url: str) -> Response | None:
        """打开指定 URL，并等待 DOM 加载完成。

        参数:
            url: 要访问的完整 URL，例如 https://practicesoftwaretesting.com/。

        返回:
            Playwright 的 Response 对象；使用 data: URL 时可能返回 None。
        """
        if not url or not url.strip():
            raise ValueError("url 不能为空")

        try:
            return self._require_page().goto(
                url,
                wait_until="domcontentloaded",
                timeout=self._timeout_ms,
            )
        except PlaywrightTimeoutError as exc:
            raise BrowserManagerError(f"打开页面超时: {url}") from exc
        except PlaywrightError as exc:
            raise BrowserManagerError(f"打开页面失败: {url}") from exc

    def set_timeout(self, timeout_ms: int) -> None:
        """设置页面导航和元素操作的默认超时时间（毫秒）。"""
        if timeout_ms <= 0:
            raise ValueError("timeout_ms 必须是大于 0 的整数")

        self._timeout_ms = timeout_ms
        if self._page is not None:
            self._page.set_default_timeout(timeout_ms)
            self._page.set_default_navigation_timeout(timeout_ms)

    def wait_until_loaded(self, timeout_ms: int | None = None) -> None:
        """等待页面触发 load 事件。"""
        timeout = self._resolve_timeout(timeout_ms)
        try:
            self._require_page().wait_for_load_state("load", timeout=timeout)
        except PlaywrightError as exc:
            raise BrowserManagerError("等待页面加载失败") from exc

    def is_page_loaded(self) -> bool:
        """检查页面当前是否已经达到可交互状态。

        该方法不会等待；如果页面正在加载，会返回 False。
        """
        try:
            state = self._require_page().evaluate(
                "() => document.readyState"
            )
        except PlaywrightError as exc:
            raise BrowserManagerError("检查页面加载状态失败") from exc
        return state in {"interactive", "complete"}

    # ------------------------------------------------------------------
    # 页面交互
    # ------------------------------------------------------------------
    def click(self, selector: str) -> None:
        """点击 CSS 选择器指定的元素。"""
        try:
            self._require_page().locator(selector).click()
        except PlaywrightError as exc:
            raise BrowserManagerError(f"点击元素失败: {selector}") from exc

    def fill(self, selector: str, value: str) -> None:
        """清空输入框并填入指定文本。"""
        try:
            self._require_page().locator(selector).fill(value)
        except PlaywrightError as exc:
            raise BrowserManagerError(f"填写输入框失败: {selector}") from exc

    def submit_form(self, selector: str) -> None:
        """提交 CSS 选择器指定的表单。

        使用 form.requestSubmit()，因此会触发表单的 HTML 校验和 submit 事件。
        选择器必须能够定位到一个 form 元素。
        """
        try:
            self._require_page().locator(selector).evaluate(
                "(form) => form.requestSubmit()"
            )
        except PlaywrightError as exc:
            raise BrowserManagerError(f"提交表单失败: {selector}") from exc

    def get_text(self, selector: str) -> str:
        """返回指定元素当前显示的文本内容。"""
        try:
            return self._require_page().locator(selector).inner_text()
        except PlaywrightError as exc:
            raise BrowserManagerError(f"获取元素文本失败: {selector}") from exc

    def save_screenshot(
        self,
        path: str | Path,
        full_page: bool = True,
    ) -> Path:
        """保存当前页面截图，返回实际保存的文件路径。

        参数:
            path: 截图文件路径，父目录不存在时会自动创建。
            full_page: 是否保存整个页面；默认 True。
        """
        target_path = Path(path)
        try:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            self._require_page().screenshot(
                path=str(target_path),
                full_page=full_page,
            )
        except (OSError, PlaywrightError) as exc:
            raise BrowserManagerError(
                f"保存页面截图失败: {target_path}"
            ) from exc
        return target_path

    # ------------------------------------------------------------------
    # 页面检查
    # ------------------------------------------------------------------
    def get_title(self) -> str:
        """返回当前页面的标题。"""
        try:
            return self._require_page().title()
        except PlaywrightError as exc:
            raise BrowserManagerError("获取页面标题失败") from exc

    def has_text(self, text: str, timeout_ms: int | None = None) -> bool:
        """等待并检查页面上是否存在可见的指定文本。

        在指定时间内找到可见文本返回 True，超时未找到返回 False。
        对“不应该出现文本”的负向检查，建议传入较短的 timeout_ms。
        """
        timeout = self._resolve_timeout(timeout_ms)
        locator = self._require_page().get_by_text(text, exact=False).filter(
            visible=True
        )
        try:
            locator.first.wait_for(
                state="visible",
                timeout=timeout,
            )
            return True
        except PlaywrightTimeoutError:
            return False
        except PlaywrightError as exc:
            raise BrowserManagerError(f"检查页面文本失败: {text}") from exc

    def is_visible(self, selector: str, timeout_ms: int | None = None) -> bool:
        """等待并检查选择器匹配的第一个元素是否可见。

        在指定时间内变为可见返回 True，超时未可见返回 False。
        """
        timeout = self._resolve_timeout(timeout_ms)
        try:
            self._require_page().locator(selector).first.wait_for(
                state="visible",
                timeout=timeout,
            )
            return True
        except PlaywrightTimeoutError:
            return False
        except PlaywrightError as exc:
            raise BrowserManagerError(f"检查元素可见性失败: {selector}") from exc

    # ------------------------------------------------------------------
    # 内部辅助方法
    # ------------------------------------------------------------------
    def _require_page(self) -> Page:
        """返回 Page 对象；浏览器尚未启动时给出明确错误。"""
        if self._page is None:
            raise BrowserManagerError(
                "浏览器尚未启动，请先调用 start()，"
                "或使用 with BrowserManager() 语句。"
            )
        return self._page

    def _resolve_timeout(self, timeout_ms: int | None) -> int:
        """解析方法参数中的超时时间；未传入时使用默认值。"""
        if timeout_ms is None:
            return self._timeout_ms
        if timeout_ms <= 0:
            raise ValueError("timeout_ms 必须是大于 0 的整数")
        return timeout_ms
