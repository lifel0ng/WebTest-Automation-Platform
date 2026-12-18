"""Streamlit 管理界面的冒烟测试。"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"
PAGE_NAMES = ("Dashboard", "Test Cases", "Run Tests", "Test Reports", "Settings")


def test_all_dashboard_pages_render() -> None:
    """五个 Streamlit 页面应能加载且不显示错误。"""
    app = AppTest.from_file(APP_PATH, default_timeout=30)
    app.run()
    assert not app.exception
    assert not app.error
    assert any("Dashboard" in title.value for title in app.title)

    for page_name in PAGE_NAMES[1:]:
        app.sidebar.radio[0].set_value(page_name).run()
        assert not app.exception
        assert not app.error
        assert any(page_name in title.value for title in app.title)
