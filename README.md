# Shadow-95 Tools

A Streamlit website with a custom 95-character Caesar cipher and a Wordle
cracker.

## Run locally

From the project directory, run:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py
```

Open `http://localhost:8501` in your browser.

## Password-based message encryption

Run the standalone encryption tool from the project directory:

```powershell
.\.venv\Scripts\python.exe .\ciphers.py\encryption_machine.py
```

Before AES-GCM encryption, it runs the message through the project's Caesar,
Vigenère, and Enigma transformations with settings derived from the
password-derived key. Decryption reverses those steps automatically. The
classical ciphers are educational transformations, not added security; the
protection comes from AES-GCM and the memory-hard Argon2id key derivation. Use
a long, unique passphrase (at least 16 characters) and keep it safe: there is
no password recovery. This is practical authenticated encryption, not
literally unbreakable encryption.

## Deploy as a public website

The app can be hosted on Streamlit Community Cloud with a private GitHub
repository. The repository can remain private while the deployed app is public.

1. Create a **private** GitHub repository for this app.
2. Push the app files to the repository: `streamlit_app.py`, `app_pages/`,
   `src/`, `games.py/`, `requirements.txt`, and `.streamlit/config.toml`.
   Include `README.md` if desired. Do not upload `.venv/` or
   `.streamlit/secrets.toml`.
3. Sign in at <https://share.streamlit.io/> with GitHub and authorize access to
   the private repository.
4. Create an app, choose the repository and branch, and set the main file to
   `streamlit_app.py`.
5. Deploy. The hosting service will provide a public URL for anyone to open.

The hosting provider controls availability and may restart or pause apps under
its plan limits; check its current uptime policy if uninterrupted 24/7 service
is required.

### Enable Wordle rejected-guess reporting

The Wordle Cracker is the app's homepage, and visitors can use it without
signing in. To report a guess rejected by Wordle, configure Google OIDC and the
following secrets in Streamlit Community Cloud's app settings. The remove
button appears only after the authorized account enters the special password.
Use the same values in `.streamlit/secrets.toml` for local testing; that file
is ignored by Git.

```toml
WORDLE_ADMIN_EMAIL = "the Google account allowed to report rejected guesses"
WORDLE_REJECT_PASSWORD = "set this privately"
GITHUB_TOKEN = "fine-grained token with Contents read/write for this repository"

[auth]
redirect_uri = "https://shadow-95-cipher.streamlit.app/oauth2callback"
cookie_secret = "a long random secret"
client_id = "Google OAuth client ID"
client_secret = "Google OAuth client secret"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Register the redirect URI with the Google OAuth client. Create a fine-grained
GitHub token restricted to this repository with **Contents: read and write**,
and never commit or share the token. For local testing, change `redirect_uri`
to `http://localhost:8501/oauth2callback` and register that URL with Google as
well. Only the account whose email matches `WORDLE_ADMIN_EMAIL`, and which also
provides the private password, can submit reports. A successful report updates
`games.py/wordle_stuff.py/rejected_wordle_words.txt` on the `main` branch and
may trigger a Streamlit redeploy.

The GitHub file is the shared source of truth. The website reads it when the
page loads. The local Wordle CLI reads and merges it when choosing a guess, and
pushes local rejections back to GitHub. To enable this on the local computer,
set `GITHUB_TOKEN` in your Windows user environment to a fine-grained token
restricted to this repository with **Contents: read and write**. Keep the token
out of source files and never commit or share it. The CLI remains usable without
the token, but it will warn that rejections are saved locally only and will not
sync to the website until a token is configured.

## Tests

Run the project tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest
```
