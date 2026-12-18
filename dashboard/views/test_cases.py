"""Test Cases 测试用例管理页面。"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.ui_helpers import format_timestamp, set_flash, status_text
from database import DatabaseManager, DatabaseManagerError
from database.models import TestCase

STATUS_OPTIONS = ("PASS", "FAIL", "SKIP")


def _case_label(case: TestCase) -> str:
    return f"{case.id} · {case.name}（{case.module}）"


def _render_case_list(cases: list[TestCase]) -> None:
    if not cases:
        st.info("当前没有测试用例。可以在“新增用例”页签中手动创建。")
        return

    modules = sorted({case.module for case in cases})
    filter_columns = st.columns([1, 1, 2])
    module_filter = filter_columns[0].selectbox("功能模块", ("全部", *modules))
    status_filter = filter_columns[1].selectbox(
        "状态",
        ("全部", *STATUS_OPTIONS),
        format_func=lambda value: "全部" if value == "全部" else status_text(value),
    )
    keyword = filter_columns[2].text_input(
        "搜索",
        placeholder="按 ID、名称或描述搜索",
    ).strip().lower()

    filtered: list[TestCase] = []
    for case in cases:
        if module_filter != "全部" and case.module != module_filter:
            continue
        if status_filter != "全部" and case.status != status_filter:
            continue
        haystack = f"{case.id} {case.name} {case.description}".lower()
        if keyword and keyword not in haystack:
            continue
        filtered.append(case)

    st.caption(f"共 {len(cases)} 条测试用例，当前显示 {len(filtered)} 条。")
    if not filtered:
        st.warning("没有符合筛选条件的测试用例。")
        return

    rows = [
        {
            "ID": case.id,
            "名称": case.name,
            "模块": case.module,
            "状态": status_text(case.status),
            "实际结果": case.actual_result or "-",
            "自动化": "pytest" if case.pytest_nodeid else "手动",
            "创建时间": format_timestamp(case.created_at),
        }
        for case in filtered
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def _render_add_form(database: DatabaseManager) -> None:
    st.caption("测试运行会自动登记自动化用例；手动新增的用例不会自动执行。")
    with st.form("add_test_case_form", clear_on_submit=True):
        name = st.text_input(
            "测试用例名称 *",
            placeholder="例如：验证错误密码登录提示",
            key="add_case_name",
        )
        module = st.text_input(
            "功能模块 *",
            placeholder="例如：登录",
            key="add_case_module",
        )
        description = st.text_area("用例描述", height=80, key="add_case_description")
        steps = st.text_area(
            "测试步骤",
            height=140,
            help="建议每行填写一个步骤。",
            key="add_case_steps",
        )
        expected_result = st.text_area(
            "预期结果",
            height=100,
            key="add_case_expected_result",
        )
        status_column, actual_column = st.columns(2)
        with status_column:
            status = st.selectbox(
                "初始状态",
                STATUS_OPTIONS,
                index=STATUS_OPTIONS.index("SKIP"),
                format_func=status_text,
                key="add_case_status",
            )
        with actual_column:
            actual_result = st.text_input(
                "初始实际结果",
                key="add_case_actual_result",
            )
        submitted = st.form_submit_button("保存测试用例", type="primary")

    if not submitted:
        return
    try:
        case_id = database.add_test_case(
            name=name,
            module=module,
            description=description,
            steps=steps,
            expected_result=expected_result,
            status=status,
            actual_result=actual_result,
        )
    except DatabaseManagerError as exc:
        st.error(f"新增失败：{exc}")
        return
    set_flash("success", f"已新增测试用例（ID {case_id}）。")
    st.rerun()


def _render_edit_form(
    database: DatabaseManager,
    selected_case: TestCase,
) -> None:
    form_key = f"edit_case_form_{selected_case.id}"
    with st.form(form_key):
        name = st.text_input(
            "测试用例名称 *",
            value=selected_case.name,
            key=f"edit_case_name_{selected_case.id}",
        )
        module = st.text_input(
            "功能模块 *",
            value=selected_case.module,
            key=f"edit_case_module_{selected_case.id}",
        )
        description = st.text_area(
            "用例描述",
            value=selected_case.description,
            height=80,
            key=f"edit_case_description_{selected_case.id}",
        )
        steps = st.text_area(
            "测试步骤",
            value=selected_case.steps,
            height=140,
            key=f"edit_case_steps_{selected_case.id}",
        )
        expected_result = st.text_area(
            "预期结果",
            value=selected_case.expected_result,
            height=100,
            key=f"edit_case_expected_result_{selected_case.id}",
        )
        status_column, actual_column = st.columns(2)
        with status_column:
            status = st.selectbox(
                "状态",
                STATUS_OPTIONS,
                index=(
                    STATUS_OPTIONS.index(selected_case.status)
                    if selected_case.status in STATUS_OPTIONS
                    else 0
                ),
                format_func=status_text,
                key=f"edit_case_status_{selected_case.id}",
            )
        with actual_column:
            actual_result = st.text_input(
                "实际结果",
                value=selected_case.actual_result,
                key=f"edit_case_actual_result_{selected_case.id}",
            )
        submitted = st.form_submit_button("保存修改", type="primary")

    if not submitted:
        return
    try:
        database.update_test_case(
            selected_case.id,
            name=name,
            module=module,
            description=description,
            steps=steps,
            expected_result=expected_result,
            status=status,
            actual_result=actual_result,
        )
    except DatabaseManagerError as exc:
        st.error(f"更新失败：{exc}")
        return
    set_flash("success", f"已更新测试用例（ID {selected_case.id}）。")
    st.rerun()


def _render_delete_form(
    database: DatabaseManager,
    selected_case: TestCase,
) -> None:
    with st.form(f"delete_case_form_{selected_case.id}"):
        st.warning("删除测试用例会同时删除它的历史执行结果。")
        if selected_case.pytest_nodeid:
            st.info(
                "该用例由 pytest 自动登记；如果对应测试仍然存在，"
                "下次运行时会重新登记。"
            )
        confirmed = st.checkbox(
            "我确认删除这个测试用例",
            key=f"delete_confirm_{selected_case.id}",
        )
        submitted = st.form_submit_button("删除测试用例")

    if not submitted:
        return
    if not confirmed:
        st.warning("请先勾选确认删除。")
        return
    if not database.delete_test_case(selected_case.id):
        st.warning("测试用例不存在或已被删除。")
        return
    set_flash("success", f"已删除测试用例（ID {selected_case.id}）。")
    st.rerun()


def _render_edit_delete(
    database: DatabaseManager,
    cases: list[TestCase],
) -> None:
    if not cases:
        st.info("当前没有可编辑的测试用例。")
        return

    cases_by_id = {case.id: case for case in cases}
    labels = {case.id: _case_label(case) for case in cases}
    selected_id = st.selectbox(
        "选择测试用例",
        options=list(cases_by_id),
        format_func=lambda case_id: labels[case_id],
        key="edit_case_select",
    )
    selected_case = cases_by_id[selected_id]

    if selected_case.pytest_nodeid:
        st.caption(f"自动化关联：{selected_case.pytest_nodeid}")
    else:
        st.caption("自动化关联：无（手动用例）")

    edit_column, delete_column = st.columns([2, 1], gap="large")
    with edit_column:
        st.markdown("#### 编辑用例")
        _render_edit_form(database, selected_case)
    with delete_column:
        st.markdown("#### 删除用例")
        _render_delete_form(database, selected_case)


def render() -> None:
    st.title("🧪 Test Cases")
    st.caption("查看、新增、编辑和删除测试用例。自动化用例的状态来自真实的测试运行。")

    database = DatabaseManager()
    cases = database.list_test_cases()
    list_tab, add_tab, edit_tab = st.tabs(["用例列表", "新增用例", "编辑 / 删除"])
    with list_tab:
        _render_case_list(cases)
    with add_tab:
        _render_add_form(database)
    with edit_tab:
        _render_edit_delete(database, cases)
