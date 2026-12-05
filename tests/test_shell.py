from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_navigation_preserves_import_draft_and_labels_examples():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    nav = app.sidebar.radio[0]
    assert nav.value == "Overview"
    for screen in ("Imports", "Exceptions", "Shift Planner", "Outcomes", "Evaluation", "Overview"):
        nav.set_value(screen).run()
        assert not app.exception
        assert app.main.title[0].value == screen
        assert "Temporary example" in app.caption[0].value
        assert app.info[0].value.startswith("No ")
        if screen == "Imports":
            assert "Row 1, unit" in app.error[0].value
            app.text_input[0].set_value("receiving-shift-2").run()
        if screen == "Exceptions":
            assert "Risk estimate unavailable" in app.warning[0].value
    nav.set_value("Imports").run()
    assert app.text_input[0].value == "receiving-shift-2"
