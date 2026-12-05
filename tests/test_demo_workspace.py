"""Exercise independent browser sessions against the real SNT-007 store."""

from pathlib import Path
from secrets import token_urlsafe

from streamlit.testing.v1 import AppTest

from sentinel.demo_workspace import DEMO_DIR_ENV, DemoWorkspace, demo_database
from sentinel.schemas import RunResult
from sentinel.sqlite_store import SQLiteStateStore


def _open_shell() -> AppTest:
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    return AppTest.from_file(str(app_path), default_timeout=20).run()


def _click(app: AppTest, label: str) -> None:
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def _reopen(app: AppTest, code: str) -> None:
    next(widget for widget in app.text_input if widget.label == "Private recovery code").set_value(code)
    _click(app, "Reopen workspace")


def test_independent_demo_sessions_can_resume_and_reset_without_changing_benchmark(tmp_path, monkeypatch):
    monkeypatch.setenv(DEMO_DIR_ENV, str(tmp_path))
    alice, bob = _open_shell(), _open_shell()
    _click(alice, "Start a synthetic workspace")
    _click(bob, "Start a synthetic workspace")
    alice_code, bob_code = alice.code[0].value, bob.code[0].value
    assert alice_code != bob_code

    database = demo_database()
    alice_workspace = DemoWorkspace.resume(database, alice_code)
    alice_marker = alice_workspace.marker()
    bob_marker = DemoWorkspace.resume(database, bob_code).marker()
    assert alice_marker.metadata.workspace_id != bob_marker.metadata.workspace_id
    assert alice_code not in alice_marker.metadata.workspace_id

    # Seed through the trusted store, even in Alice's partition, to exercise reset
    # against an actual saved result. The browser has no command to write a result.
    with SQLiteStateStore(database, workspace_id=alice_marker.metadata.workspace_id) as store:
        benchmark = store.save_experiment_run(RunResult(
            run_id="test-synthetic-canary", policy="storage-probe", scenario_version="snt-009-test",
            seed=1, config_version="snt-009-test", model_version=None, synthetic=True,
            runtime_seconds=0, components=(), status="incomplete", failure_reason="Test marker",
        ))
        assert store.load_controller_input(alice_marker.metadata.created_at).history == ()

    alice_reconnected = _open_shell()
    _reopen(alice_reconnected, token_urlsafe(32))
    assert alice_reconnected.error[0].value == "That code did not open a saved workspace."
    assert not alice_reconnected.success
    _reopen(alice_reconnected, alice_code)
    assert alice_reconnected.code[0].value == alice_code
    assert alice_reconnected.success[0].value == alice.success[0].value

    alice_reconnected.sidebar.radio[0].set_value("Imports").run()
    alice_reconnected.text_input[0].set_value("Synthetic draft").run()
    _click(alice_reconnected, "Reset my synthetic workspace")
    assert not alice_reconnected.success
    assert alice_reconnected.text_input[0].value == ""
    assert DemoWorkspace.resume(database, alice_code) is None
    bob.run()
    assert bob.code[0].value == bob_code
    assert DemoWorkspace.resume(database, bob_code).marker() == bob_marker

    with SQLiteStateStore(database, workspace_id=alice_marker.metadata.workspace_id) as store:
        assert store.get_experiment_run(benchmark.run.run_id) == benchmark
