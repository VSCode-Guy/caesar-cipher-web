# Shadow-95 Cipher

A Streamlit web interface for encrypting, decrypting, and analyzing text with a
custom 95-character Caesar-style alphabet.

## Run locally

From the project directory, run:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py
```

Open `http://localhost:8501` in your browser.

## Deploy as a public website

The app can be hosted on Streamlit Community Cloud with a private GitHub
repository. The repository can remain private while the deployed app is public.

1. Create a **private** GitHub repository for this app.
2. Push the app files to the repository: `streamlit_app.py`, `src/`,
   `requirements.txt`, and `.streamlit/config.toml`. Include `README.md` if
   desired. Do not upload `.venv/`.
3. Sign in at <https://share.streamlit.io/> with GitHub and authorize access to
   the private repository.
4. Create an app, choose the repository and branch, and set the main file to
   `streamlit_app.py`.
5. Deploy. The hosting service will provide a public URL for anyone to open.

The hosting provider controls availability and may restart or pause apps under
its plan limits; check its current uptime policy if uninterrupted 24/7 service
is required.

## Tests

Run the cipher tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest
```
