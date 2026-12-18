"""项目级默认配置。

后续的 Streamlit Settings 页面会在这个模块的基础上提供可修改的配置。
"""

# 当前统一用于练习自动化测试的公开网站。
BASE_URL = "https://practicesoftwaretesting.com/"

# 页面导航和页面元素操作的默认超时时间，单位为毫秒。
DEFAULT_TIMEOUT_MS = 30_000

# 自动化测试默认使用无界面模式。
HEADLESS = True
