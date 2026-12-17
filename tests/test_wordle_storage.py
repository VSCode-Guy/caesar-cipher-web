import base64
import json
import sys
from pathlib import Path

import pytest

WORDLE_DIRECTORY = (
    Path(__file__).resolve().parents[1] / "games.py" / "wordle_stuff.py"
)
sys.path.insert(0, str(WORDLE_DIRECTORY))

import wordle_storage


def test_rejected_words_are_validated_and_saved_locally(tmp_path, monkeypatch):
    rejected_file = tmp_path / "rejected_wordle_words.txt"
    monkeypatch.setattr(wordle_storage, "REJECTED_WORDS_FILE", rejected_file)

    rejected_words = set()
    wordle_storage.remember_rejected_word("CRANE", rejected_words)
    wordle_storage.remember_rejected_word("crane", rejected_words)

    assert rejected_file.read_text(encoding="ascii") == "crane\n"
    assert wordle_storage.load_rejected_words() == {"crane"}
    with pytest.raises(ValueError):
        wordle_storage.remember_rejected_word("tryon!", rejected_words)


def test_github_update_merges_rejections_and_preserves_existing_file(monkeypatch):
    original_words = {"crane"}
    encoded_contents = base64.b64encode(b"crane\n").decode("ascii")
    requests = []

    class FakeResponse:
        def __init__(self, content=b""):
            self.content = content

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return self.content

    def fake_urlopen(request, timeout):
        requests.append(request)
        if request.get_method() == "GET":
            response_body = json.dumps(
                {"sha": "existing-sha", "content": encoded_contents}
            ).encode("utf-8")
            return FakeResponse(response_body)
        assert request.get_method() == "PUT"
        payload = json.loads(request.data.decode("utf-8"))
        saved_words = set(
            base64.b64decode(payload["content"]).decode("ascii").splitlines()
        )
        assert saved_words == original_words | {"slate"}
        assert payload["sha"] == "existing-sha"
        assert payload["branch"] == wordle_storage.WORDLE_BRANCH
        return FakeResponse()

    monkeypatch.setattr(wordle_storage, "urlopen", fake_urlopen)

    assert wordle_storage.commit_rejected_word_to_github("SLATE", "test-token") == {
        "crane",
        "slate",
    }
    assert [request.get_method() for request in requests] == ["GET", "PUT"]


def test_sync_merges_github_and_local_rejections(monkeypatch, tmp_path):
    rejected_file = tmp_path / "rejected_wordle_words.txt"
    rejected_file.write_text("crane\n", encoding="ascii")
    monkeypatch.setattr(wordle_storage, "REJECTED_WORDS_FILE", rejected_file)
    encoded_contents = base64.b64encode(b"slate\n").decode("ascii")
    requests = []

    class FakeResponse:
        def __init__(self, content=b""):
            self.content = content

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return self.content

    def fake_urlopen(request, timeout):
        requests.append(request)
        if request.get_method() == "GET":
            response_body = json.dumps(
                {"sha": "existing-sha", "content": encoded_contents}
            ).encode("utf-8")
            return FakeResponse(response_body)

        payload = json.loads(request.data.decode("utf-8"))
        saved_words = set(
            base64.b64decode(payload["content"]).decode("ascii").splitlines()
        )
        assert saved_words == {"crane", "slate"}
        assert payload["sha"] == "existing-sha"
        return FakeResponse()

    monkeypatch.setattr(wordle_storage, "urlopen", fake_urlopen)

    synced_words = wordle_storage.sync_rejected_words(
        "test-token", wordle_storage.load_rejected_words()
    )

    assert synced_words == {"crane", "slate"}
    assert rejected_file.read_text(encoding="ascii") == "crane\nslate\n"
    assert [request.get_method() for request in requests] == ["GET", "PUT"]


def test_load_rejected_words_reads_shared_github_list(monkeypatch):
    encoded_contents = base64.b64encode(b"slate\n").decode("ascii")

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(
                {"sha": "existing-sha", "content": encoded_contents}
            ).encode("utf-8")

    def fake_urlopen(request, timeout):
        assert request.get_method() == "GET"
        return FakeResponse()

    monkeypatch.setattr(wordle_storage, "urlopen", fake_urlopen)

    assert wordle_storage.load_rejected_words("test-token") == {"slate"}
