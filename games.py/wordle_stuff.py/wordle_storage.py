import base64
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

WORDLE_REPOSITORY = "VSCode-Guy/caesar-cipher-web"
WORDLE_BRANCH = "main"
REJECTED_WORDS_PATH = "games.py/wordle_stuff.py/rejected_wordle_words.txt"
REJECTED_WORDS_FILE = Path(__file__).with_name("rejected_wordle_words.txt")


def parse_rejected_words(contents: str) -> set[str]:
    words = {line.strip().lower() for line in contents.splitlines() if line.strip()}
    invalid_words = {
        word
        for word in words
        if len(word) != 5 or not word.isascii() or not word.isalpha()
    }
    if invalid_words:
        raise ValueError(
            "Rejected-word list contains invalid entries: "
            f"{', '.join(sorted(invalid_words))}"
        )
    return words


def load_rejected_words(token: str | None = None) -> set[str]:
    if token:
        rejected_words, _ = _read_rejected_words_from_github(token)
        return rejected_words
    if not REJECTED_WORDS_FILE.exists():
        return set()
    return parse_rejected_words(REJECTED_WORDS_FILE.read_text(encoding="ascii"))


def remember_rejected_word(
    word: str, rejected_words: set[str], github_token: str | None = None
) -> None:
    normalized = word.strip().lower()
    if len(normalized) != 5 or not normalized.isascii() or not normalized.isalpha():
        raise ValueError("A rejected guess must be exactly five ASCII letters.")
    if normalized in rejected_words and not github_token:
        return
    if github_token:
        updated_words = _update_rejected_words_on_github({normalized}, github_token)
        _write_rejected_words(updated_words)
        rejected_words.update(updated_words)
    else:
        with REJECTED_WORDS_FILE.open("a", encoding="ascii") as rejected_file:
            rejected_file.write(f"{normalized}\n")
        rejected_words.add(normalized)


def sync_rejected_words(token: str, local_words: set[str]) -> set[str]:
    if not token:
        raise ValueError("A GitHub token is required to synchronize rejected guesses.")
    normalized_words = parse_rejected_words("\n".join(local_words))
    updated_words = _update_rejected_words_on_github(normalized_words, token)
    _write_rejected_words(updated_words)
    return updated_words


def commit_rejected_word_to_github(word: str, token: str) -> set[str]:
    normalized = word.strip().lower()
    if len(normalized) != 5 or not normalized.isascii() or not normalized.isalpha():
        raise ValueError("A rejected guess must be exactly five ASCII letters.")
    return _update_rejected_words_on_github({normalized}, token)


def _read_rejected_words_from_github(token: str) -> tuple[set[str], str]:
    if not token:
        raise ValueError("A GitHub token is required to read rejected guesses.")
    api_path = quote(REJECTED_WORDS_PATH, safe="/")
    file_url = (
        f"https://api.github.com/repos/{WORDLE_REPOSITORY}/contents/"
        f"{api_path}?ref={WORDLE_BRANCH}"
    )
    request = Request(file_url, headers=_github_headers(token))
    try:
        with urlopen(request, timeout=10) as response:
            file_info = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise RuntimeError(
            f"Could not read rejected words from GitHub (HTTP {error.code})."
        ) from error
    except URLError as error:
        raise RuntimeError(
            f"Could not reach GitHub to read rejected words: {error.reason}"
        ) from error

    contents = base64.b64decode(file_info["content"]).decode("ascii")
    return parse_rejected_words(contents), file_info["sha"]


def _github_headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": "wordle-cracker",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _update_rejected_words_on_github(
    words_to_add: set[str], token: str
) -> set[str]:
    if not token:
        raise ValueError("A GitHub token is required to persist rejected guesses.")
    words_to_add = parse_rejected_words("\n".join(words_to_add))
    api_path = quote(REJECTED_WORDS_PATH, safe="/")
    file_url = (
        f"https://api.github.com/repos/{WORDLE_REPOSITORY}/contents/"
        f"{api_path}?ref={WORDLE_BRANCH}"
    )
    headers = _github_headers(token)

    for attempt in range(3):
        current_words, sha = _read_rejected_words_from_github(token)
        updated_words = current_words | words_to_add
        if updated_words == current_words:
            return current_words

        payload = {
            "message": "Sync rejected Wordle guesses",
            "content": base64.b64encode(
                ("\n".join(sorted(updated_words)) + "\n").encode("ascii")
            ).decode("ascii"),
            "branch": WORDLE_BRANCH,
            "sha": sha,
        }

        update_request = Request(
            file_url.split("?")[0],
            data=json.dumps(payload).encode("utf-8"),
            headers={**headers, "Content-Type": "application/json"},
            method="PUT",
        )
        try:
            with urlopen(update_request, timeout=10):
                pass
        except HTTPError as error:
            if error.code == 409 and attempt < 2:
                continue
            raise RuntimeError(
                f"Could not save rejected words to GitHub (HTTP {error.code})."
            ) from error
        except URLError as error:
            raise RuntimeError(
                f"Could not reach GitHub to save rejected words: {error.reason}"
            ) from error

        return updated_words

    raise RuntimeError("Could not save rejected words after concurrent updates.")


def _write_rejected_words(rejected_words: set[str]) -> None:
    contents = "\n".join(sorted(rejected_words))
    if contents:
        contents += "\n"
    REJECTED_WORDS_FILE.write_text(contents, encoding="ascii")
