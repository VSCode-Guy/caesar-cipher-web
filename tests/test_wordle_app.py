from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_ENTRYPOINT = PROJECT_ROOT / "streamlit_app.py"


def test_wordle_is_homepage_and_user_can_request_another_suggestion():
    app = AppTest.from_file(str(APP_ENTRYPOINT), default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "Wordle Cracker"

    original_suggestion = app.session_state["wordle_suggestion"]
    app.button(key="wordle_another_suggestion").click().run()

    assert not app.exception
    second_suggestion = app.session_state["wordle_suggestion"]
    assert second_suggestion != original_suggestion

    app.button(key="wordle_another_suggestion").click().run()

    assert not app.exception
    assert app.session_state["wordle_suggestion"] not in {
        original_suggestion,
        second_suggestion,
    }
