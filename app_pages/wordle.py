import hmac
import sys
from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORDLE_DIRECTORY = PROJECT_ROOT / "games.py" / "wordle_stuff.py"
sys.path.insert(0, str(WORDLE_DIRECTORY))

from wordle_cracker import MAX_GUESSES, choose_guess, filter_candidates
from wordle_game import valid_guesses
from wordle_storage import commit_rejected_word_to_github, load_rejected_words

st.title("Wordle Cracker")
st.caption(
    "Enter the color pattern for each suggested guess. "
    "G = green, Y = yellow, B = gray."
)

if "wordle_history" not in st.session_state:
    st.session_state.wordle_history = []
if "wordle_suggestion" not in st.session_state:
    st.session_state.wordle_suggestion = None
if "wordle_rejected_attempts" not in st.session_state:
    st.session_state.wordle_rejected_attempts = []
if "wordle_solved" not in st.session_state:
    st.session_state.wordle_solved = False
if "wordle_skipped_suggestions" not in st.session_state:
    st.session_state.wordle_skipped_suggestions = []
if "wordle_reject_nonce" not in st.session_state:
    st.session_state.wordle_reject_nonce = 0

try:
    github_token = st.secrets.get("GITHUB_TOKEN", "")
except StreamlitSecretNotFoundError:
    github_token = ""

try:
    rejected_words = load_rejected_words(github_token or None)
except RuntimeError as error:
    st.error(f"Could not load the shared rejected-word list: {error}")
    st.stop()

rejected_words.update(st.session_state.wordle_rejected_attempts)
guess_bank = valid_guesses - rejected_words
candidate_words = set(guess_bank)
used_guesses = set()
for previous_guess, previous_feedback in st.session_state.wordle_history:
    candidate_words = filter_candidates(
        candidate_words, previous_guess, previous_feedback
    )
    used_guesses.add(previous_guess)

if (
    not st.session_state.wordle_solved
    and len(st.session_state.wordle_history) < MAX_GUESSES
    and candidate_words
):
    suggestion = st.session_state.wordle_suggestion
    if suggestion is None or suggestion in rejected_words or suggestion in used_guesses:
        suggestion = choose_guess(
            candidate_words,
            used_guesses | set(st.session_state.wordle_skipped_suggestions),
            guess_bank,
        )
        st.session_state.wordle_suggestion = suggestion
else:
    suggestion = None

if st.session_state.wordle_history:
    st.subheader("Previous guesses")
    for guess, feedback in st.session_state.wordle_history:
        st.markdown(f"`{guess.upper()}` → `{feedback.upper()}`")

if st.session_state.wordle_solved:
    st.success(f"Solved in {len(st.session_state.wordle_history)} accepted guesses.")
elif not candidate_words:
    st.error("No possible words remain. Check the feedback entered above.")
elif len(st.session_state.wordle_history) >= MAX_GUESSES:
    st.info("All six accepted guesses have been used.")
elif suggestion is None:
    st.error("No valid guess is available from the current word list.")
else:
    st.subheader("Suggested guess")
    st.code(suggestion.upper(), language=None)
    st.caption(f"{len(candidate_words):,} possible words remain.")

    if st.button("Suggest another word", key="wordle_another_suggestion"):
        skipped_suggestions = set(st.session_state.wordle_skipped_suggestions)
        skipped_suggestions.add(suggestion)
        next_suggestion = choose_guess(
            set(candidate_words),
            used_guesses | skipped_suggestions,
            guess_bank,
        )
        if next_suggestion is None:
            st.info("There are no other unused valid suggestions.")
        else:
            st.session_state.wordle_skipped_suggestions = sorted(
                skipped_suggestions
            )
            st.session_state.wordle_suggestion = next_suggestion
            st.rerun()

    with st.form("wordle_feedback_form"):
        feedback = st.text_input(
            "Feedback (five G/Y/B letters)",
            placeholder="e.g. yybyg",
            max_chars=5,
        )
        submit_feedback = st.form_submit_button(
            "Apply feedback",
            type="primary",
            width="stretch",
        )

    if submit_feedback:
        normalized_feedback = feedback.strip().lower()
        if len(normalized_feedback) != 5 or any(
            code not in "gyb" for code in normalized_feedback
        ):
            st.error("Enter exactly five letters using G, Y, and B.")
        elif not filter_candidates(
            candidate_words, suggestion, normalized_feedback
        ):
            st.error("That pattern leaves no possible words. Check the colors.")
        else:
            st.session_state.wordle_history.append(
                (suggestion, normalized_feedback)
            )
            st.session_state.wordle_solved = normalized_feedback == "ggggg"
            st.session_state.wordle_suggestion = None
            st.session_state.wordle_skipped_suggestions = []
            st.rerun()

with st.expander("Wordle rejected this guess?"):
    st.write(
        "A rejected guess does not count toward your six guesses. "
        "Sign in and confirm it with the special password to remove it "
        "from future suggestions for everyone."
    )
    if not github_token:
        st.info(
            "Shared rejected-word synchronization is not configured. "
            "Add GITHUB_TOKEN to Streamlit secrets to sync with the CLI."
        )
    if suggestion is None:
        st.info("There is no current suggestion to report.")
    else:
        try:
            auth_configured = "auth" in st.secrets
        except StreamlitSecretNotFoundError:
            auth_configured = False

        if not auth_configured:
            st.warning(
                "Rejected-word reporting is not enabled until sign-in is configured."
            )
        elif not st.user.is_logged_in:
            if st.button("Sign in to report a rejected guess"):
                st.login()
        elif not st.secrets.get("WORDLE_ADMIN_EMAIL", ""):
            st.error("Rejected-word reporting needs WORDLE_ADMIN_EMAIL in Streamlit secrets.")
        elif not hmac.compare_digest(
            (st.user.get("email", "") or "").casefold(),
            st.secrets["WORDLE_ADMIN_EMAIL"].strip().casefold(),
        ):
            st.error("This signed-in account is not authorized to report rejected guesses.")
        else:
            expected_password = st.secrets.get("WORDLE_REJECT_PASSWORD", "")
            github_token = st.secrets.get("GITHUB_TOKEN", "")
            if not expected_password or not github_token:
                st.error(
                    "Rejected-word reporting needs WORDLE_REJECT_PASSWORD "
                    "and GITHUB_TOKEN in Streamlit secrets."
                )
            else:
                password_key = (
                    f"wordle_reject_password_{st.session_state.wordle_reject_nonce}_"
                    f"{suggestion}"
                )
                password = st.text_input(
                    "Special password",
                    type="password",
                    key=password_key,
                )
                if password and not hmac.compare_digest(
                    password, expected_password
                ):
                    st.error("That password is not correct.")
                elif password:
                    if st.button(
                        f"Remove {suggestion.upper()} from the shared list",
                        key=f"wordle_remove_rejected_{suggestion}",
                    ):
                        try:
                            commit_rejected_word_to_github(suggestion, github_token)
                        except RuntimeError as error:
                            st.error(str(error))
                        else:
                            st.session_state.wordle_rejected_attempts.append(
                                suggestion
                            )
                            st.session_state.wordle_suggestion = None
                            st.session_state.wordle_reject_nonce += 1
                            st.success(
                                f"{suggestion.upper()} was removed from future suggestions."
                            )
                            st.rerun()

if st.session_state.wordle_rejected_attempts:
    st.caption(
        "Rejected in this session: "
        + ", ".join(word.upper() for word in st.session_state.wordle_rejected_attempts)
    )

if st.button("Start over", key="wordle_reset"):
    st.session_state.wordle_reject_nonce += 1
    for state_key in (
        "wordle_history",
        "wordle_suggestion",
        "wordle_rejected_attempts",
        "wordle_solved",
        "wordle_skipped_suggestions",
    ):
        st.session_state.pop(state_key, None)
    st.rerun()
