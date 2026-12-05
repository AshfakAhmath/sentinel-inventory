"""Streamlit entry point for the six-screen warehouse shell."""

import streamlit as st

from sentinel.shell import ExampleScreens, ScreenService


def save_batch_draft():
    st.session_state["batch_draft"] = st.session_state["_batch_input"]


def show_shell(service: ScreenService):
    st.sidebar.title("Sentinel 2.0")
    screen = st.sidebar.radio("Workspace", (
        "Overview", "Imports", "Exceptions", "Shift Planner", "Outcomes", "Evaluation",
    ))
    st.title(screen)
    with st.spinner(f"Loading {screen.lower()}…"):
        response = service.load(screen)

    if response.example:
        st.caption("Temporary example response · Read-only preview")
    st.info(response.message)

    if screen == "Imports":
        st.session_state["_batch_input"] = st.session_state.get("batch_draft", "")
        st.text_input("Batch reference draft", key="_batch_input", on_change=save_batch_draft,
                      help="Retained while you navigate this session.")
    if response.issue:
        issue = response.issue
        st.error(f"Validation error · Row {issue.row}, {issue.field} — {issue.message}")
    if response.risk and response.risk.probability is None:
        st.warning(f"Risk estimate unavailable · {response.risk.unavailable_reason}")


st.set_page_config(page_title="Sentinel 2.0", layout="wide")
show_shell(ExampleScreens())
