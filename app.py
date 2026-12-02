"""Minimal Streamlit bootstrap entrypoint for Sentinel 2.0 (SNT-002).

This file verifies that the reproducible local Python/Streamlit environment
launches cleanly. The full application shell, navigation, schemas, controller,
and simulator belong to later backlog tasks (SNT-003 through SNT-049).
"""

from __future__ import annotations

import platform
import sqlite3

import numpy as np
import pandas as pd
import scipy
import sklearn
import streamlit as st

import sentinel

st.set_page_config(
    page_title="Sentinel 2.0 - Environment Bootstrap",
    layout="wide",
)

st.title("Sentinel 2.0")
st.caption(
    "Uncertainty-aware corrective action planning for warehouse inventory "
    f"(package {sentinel.__version__})"
)

st.info(
    "This is the SNT-002 local environment bootstrap. The multi-screen "
    "application shell is planned in SNT-006; no risk model, optimizer, "
    "persistent workflow, or simulation results are active yet."
)

st.subheader("Verified local runtime")
env_rows = [
    {"Component": "Python", "Version": platform.python_version()},
    {"Component": "Streamlit", "Version": st.__version__},
    {"Component": "pandas", "Version": pd.__version__},
    {"Component": "NumPy", "Version": np.__version__},
    {"Component": "scikit-learn", "Version": sklearn.__version__},
    {"Component": "SciPy", "Version": scipy.__version__},
    {"Component": "SQLite (stdlib)", "Version": sqlite3.sqlite_version},
]
st.table(pd.DataFrame(env_rows))
