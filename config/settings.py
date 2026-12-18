"""项目级默认配置。

默认值可以通过环境变量覆盖，便于 Streamlit 测试执行器为单次运行传入参数。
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
DEFAULT_BASE_URL = "https://practicesoftwaretesting.com/"


def _env_bool(name: str, default: bool) -> bool:
    """读取布尔环境变量，未设置或无法识别时返回默认值。"""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int, minimum: int = 1) -> int:
    """读取整数环境变量，未设置或无效时返回默认值。"""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    return max(value, minimum)


BASE_URL = (
    os.getenv("WEBTEST_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
)

# 页面导航和页面元素操作的默认超时时间，单位为毫秒。
DEFAULT_TIMEOUT_MS = _env_int("WEBTEST_TIMEOUT_MS", 30_000, minimum=100)

# 自动化测试默认使用无界面模式。
HEADLESS = _env_bool("WEBTEST_HEADLESS", True)

# 登录测试使用的演示账号。凭据只从环境变量或本地 .env 文件读取，
# 不会提交到 Git 仓库。
TEST_USER_EMAIL = os.getenv("WEBTEST_USER_EMAIL", "")
TEST_USER_PASSWORD = os.getenv("WEBTEST_USER_PASSWORD", "")
