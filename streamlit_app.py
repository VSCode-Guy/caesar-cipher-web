import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent


st.set_page_config(
    page_title="Shadow-95 Tools",
    page_icon=":material/apps:",
    layout="centered",
)

sys.path.insert(0, str(PROJECT_ROOT))

page = st.navigation(
    [
        st.Page(
            "app_pages/cipher.py",
            title="Cipher",
            icon=":material/encrypted:",
        ),
        st.Page(
            "app_pages/wordle.py",
            title="Wordle Cracker",
            icon=":material/grid_on:",
            default=True,
        ),
    ],
    position="top",
)
page.run()
