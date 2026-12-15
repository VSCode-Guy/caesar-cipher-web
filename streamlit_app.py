import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.cipher_logic import ALPHABET, analyze, decrypt, encrypt, shifted_alphabet


st.set_page_config(
    page_title="Shadow-95 Cipher",
    page_icon=":material/encrypted:",
    layout="centered",
)

st.title("Shadow-95 Cipher")
st.caption("Encrypt, decrypt, and analyze text with a custom 95-character Caesar cipher.")

operation = st.segmented_control(
    "Operation",
    options=["Encrypt", "Decrypt", "Analyze"],
    default="Encrypt",
)

if operation == "Analyze":
    message = st.text_area("Ciphertext", height=180, key="analyze_message")
    if st.button("Analyze shifts", type="primary", width="stretch", key="analyze_button"):
        if not message:
            st.warning("Enter ciphertext to analyze.")
        else:
            candidates = analyze(message)
            st.subheader("Most likely decryptions")
            for rank, (shift, result, score) in enumerate(candidates[:5], start=1):
                with st.container(border=True):
                    st.markdown(f"**{rank}. Shift {shift}**")
                    st.code(result or " ", language=None)
else:
    left, right = st.columns(2)
    with left:
        message = st.text_area(
            "Text",
            height=180,
            key=f"{operation.lower()}_message",
        )
    with right:
        shift = st.number_input(
            "Shift",
            min_value=-95,
            max_value=95,
            value=5,
            step=1,
        )

    show_alphabet = st.toggle("Show shifted alphabet")

    if st.button(operation, type="primary", width="stretch", key="transform_button"):
        if not message:
            st.warning("Enter text before continuing.")
        else:
            result = encrypt(message, shift) if operation == "Encrypt" else decrypt(message, shift)
            st.subheader("Result")
            st.code(result, language=None)

    if show_alphabet:
        rows = shifted_alphabet(shift)
        st.subheader("Shifted alphabet")
        st.dataframe(
            [{"Original": original, "Shifted": shifted} for original, shifted in rows],
            hide_index=True,
            height=300,
            width="stretch",
        )

with st.expander("About this cipher"):
    st.write(
        f"It uses an alphabet of {len(ALPHABET)} printable characters. "
        "Unknown characters are preserved unchanged. The analyzer is heuristic "
        "and may need several of its suggested shifts to find the correct message."
    )
