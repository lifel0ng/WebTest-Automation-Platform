"""项目级默认配置。

后续的 Streamlit Settings 页面会在这个模块的基础上提供可修改的配置。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录，用于定位本地 .env 文件。
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# 项目名称和运行产物目录。
PROJECT_NAME = "WebTest Automation Platform"
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "webtest.db"

# 当前统一用于练习自动化测试的公开网站。
BASE_URL = "https://practicesoftwaretesting.com/"

# 页面导航和页面元素操作的默认超时时间，单位为毫秒。
DEFAULT_TIMEOUT_MS = 30_000

# 自动化测试默认使用无界面模式。
HEADLESS = True

# 登录测试使用的演示账号。凭据只从环境变量或本地 .env 文件读取，
# 不会提交到 Git 仓库。
TEST_USER_EMAIL = os.getenv("WEBTEST_USER_EMAIL", "")
TEST_USER_PASSWORD = os.getenv("WEBTEST_USER_PASSWORD", "")
