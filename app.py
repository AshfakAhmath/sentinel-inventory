"""Streamlit entry point for the six-screen warehouse shell."""

import logging
import sqlite3

import streamlit as st

from sentinel.demo_workspace import DemoWorkspace, demo_database
from sentinel.shell import ExampleScreens, ScreenService
from sentinel.storage import StorageError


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


def show_demo_workspace():
    try:
        database = demo_database()
        if database is None:
            return
        with st.sidebar.expander("Demo storage check"):
            st.caption("Synthetic workspace for checking saved data after a restart.")
            access_code = st.session_state.get("demo_access_code")
            workspace = DemoWorkspace(database, access_code) if access_code else None
            marker = workspace.marker() if workspace else None
            if marker is not None:
                st.success(f"Synthetic marker saved at {marker.metadata.created_at.isoformat()}")
                st.caption("Keep this private code to reopen your workspace after a restart.")
                st.code(workspace.access_code, language=None)
                if st.button("Reset my synthetic workspace"):
                    workspace.reset()
                    st.session_state.pop("demo_access_code", None)
                    st.session_state.pop("batch_draft", None)
                    st.rerun()
                return

            if st.button("Start a synthetic workspace"):
                st.session_state["demo_access_code"] = DemoWorkspace.start(database).access_code
                st.rerun()
            with st.form("resume_demo_workspace", clear_on_submit=True):
                entered_code = st.text_input("Private recovery code", type="password", max_chars=43)
                if st.form_submit_button("Reopen workspace"):
                    workspace = DemoWorkspace.resume(database, entered_code)
                    if workspace is None:
                        st.error("That code did not open a saved workspace.")
                    else:
                        st.session_state["demo_access_code"] = workspace.access_code
                        st.rerun()
    except (OSError, sqlite3.Error, StorageError):
        logging.getLogger(__name__).exception("Synthetic demo storage is unavailable")
        st.sidebar.error("Demo storage is unavailable. Contact the deployment owner.")


st.set_page_config(page_title="Sentinel 2.0", layout="wide")
show_shell(ExampleScreens())
show_demo_workspace()
