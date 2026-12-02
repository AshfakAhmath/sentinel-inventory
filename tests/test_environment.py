"""Environment and bootstrap launch checks for SNT-002."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
import streamlit as st
from scipy.optimize import milp
from sklearn.linear_model import LogisticRegression
from streamlit.testing.v1 import AppTest

import sentinel

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_supported_python_version() -> None:
    """Verify the active interpreter matches the team-supported Python 3.13."""
    assert sys.version_info[:2] == (3, 13), (
        f"Expected Python 3.13.x, got {sys.version_info.major}.{sys.version_info.minor}"
    )


def test_baseline_stack_imports() -> None:
    """Verify the approved Python/Streamlit baseline dependencies are available."""
    assert sentinel.__version__
    assert st.__version__
    assert pd.__version__
    assert np.__version__
    assert sklearn.__version__
    assert scipy.__version__
    assert sqlite3.sqlite_version
    assert LogisticRegression is not None
    assert callable(milp)


def test_streamlit_bootstrap_launches() -> None:
    """Verify app.py runs cleanly in Streamlit's headless test harness."""
    app_path = REPO_ROOT / "app.py"
    assert app_path.is_file(), "Expected app.py at the repository root"

    app = AppTest.from_file(str(app_path))
    app.run(timeout=15)

    assert not app.exception, f"Bootstrap app raised an exception: {app.exception}"
    assert any("Sentinel 2.0" in title.value for title in app.title)
