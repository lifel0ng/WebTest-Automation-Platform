"""WebTest Automation Platform 的 Streamlit 应用入口。"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from config import settings
from dashboard.ui_helpers import show_flash
from dashboard.views import (
    overview,
    run_tests,
    settings_page,
    test_cases,
    test_reports,
)
from database import DatabaseManager, DatabaseManagerError

PAGES = {
    "Dashboard": overview.render,
    "Test Cases": test_cases.render,
    "Run Tests": run_tests.render,
    "Test Reports": test_reports.render,
    "Settings": settings_page.render,
}

PAGE_ICONS = {
    "Dashboard": "📊",
    "Test Cases": "🧪",
    "Run Tests": "🚀",
    "Test Reports": "📈",
    "Settings": "⚙️",
}


def _render_sidebar() -> str:
    """渲染侧边栏并返回当前页面名称。"""
    with st.sidebar:
        st.title("🧪 WebTest")
        st.caption("Automation Platform")
        page = st.radio(
            "页面导航",
            options=list(PAGES),
            format_func=lambda name: f"{PAGE_ICONS[name]} {name}",
            label_visibility="collapsed",
        )
        st.divider()

        try:
            database = DatabaseManager()
            case_count = len(database.list_test_cases())
            run_count = len(database.list_run_summaries(limit=10_000))
        except DatabaseManagerError as exc:
            st.warning(f"数据库读取失败：{exc}")
        else:
            st.caption(f"测试用例：{case_count}")
            st.caption(f"历史批次：{run_count}")
            st.caption(f"数据库：{settings.DATABASE_PATH.name}")

        st.divider()
        st.caption("项目默认站点")
        st.caption(settings.BASE_URL)
        st.markdown(
            "[GitHub 仓库](https://github.com/lifel0ng/WebTest-Automation-Platform)"
        )
    return page


def main() -> None:
    st.set_page_config(
        page_title="WebTest Automation Platform",
        page_icon="🧪",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    page = _render_sidebar()
    show_flash()
    try:
        PAGES[page]()
    except DatabaseManagerError as exc:
        st.error(f"数据库访问失败：{exc}")
        st.caption("请检查 data/webtest.db 的读写权限，或稍后重试。")
    except Exception as exc:
        st.error("页面加载失败，请展开下面的错误信息进行排查。")
        st.exception(exc)


main()
