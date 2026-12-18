from tube2txt.api import Api
from tube2txt import api as api_module
from tube2txt.core import fetcher, runner, settings


def test_empty_link_asks_for_a_link():
    result = Api().find_videos("   ")
    assert result["ok"] is False
    assert "Paste a link" in result["error"]


def test_link_without_scheme_gets_https(monkeypatch):
    seen = []
    monkeypatch.setattr(fetcher, "fetch_videos", lambda link: seen.append(link) or {"kind": "Video", "name": "x", "videos": []})
    Api().find_videos("youtube.com/@chan")
    assert seen == ["https://youtube.com/@chan"]


def test_success_returns_ok_and_the_fetch_result(monkeypatch):
    monkeypatch.setattr(fetcher, "fetch_videos", lambda link: {"kind": "Playlist", "name": "P", "videos": [1, 2]})
    result = Api().find_videos("https://youtube.com/playlist?list=x")
    assert result == {"ok": True, "kind": "Playlist", "name": "P", "videos": [1, 2]}


def test_any_failure_becomes_a_friendly_error(monkeypatch):
    def boom(link):
        raise RuntimeError("secret stack trace text")

    monkeypatch.setattr(fetcher, "fetch_videos", boom)
    result = Api().find_videos("https://youtube.com/watch?v=x")
    assert result["ok"] is False
    assert "secret" not in result["error"]


def test_download_needs_at_least_one_video():
    result = Api().start_download([], "C:/out")
    assert result == {"ok": False, "error": "Tick at least one video."}


def test_download_needs_a_folder():
    result = Api().start_download([{"id": "a", "title": "T"}], "")
    assert result == {"ok": False, "error": "Choose a folder first."}


def test_download_returns_the_runner_result(monkeypatch):
    outcome = {"saved": [1], "no_captions": [], "failed": []}
    monkeypatch.setattr(runner, "run", lambda videos, folder: outcome)
    result = Api().start_download([{"id": "a", "title": "T"}], "C:/out")
    assert result == {"ok": True, **outcome}


def test_download_turns_a_folder_error_into_a_friendly_message(monkeypatch):
    def cannot_write(videos, folder):
        raise PermissionError("denied")

    monkeypatch.setattr(runner, "run", cannot_write)
    result = Api().start_download([{"id": "a", "title": "T"}], "C:/locked")
    assert result["ok"] is False
    assert "folder" in result["error"]


class FakeWindow:
    def __init__(self, chosen):
        self.chosen = chosen

    def create_file_dialog(self, kind):
        return self.chosen


def test_pick_folder_saves_the_choice(monkeypatch):
    saved = []
    monkeypatch.setattr(api_module.webview, "windows", [FakeWindow(("C:/picked",))])
    monkeypatch.setattr(settings, "load", lambda: {"folder": ""})
    monkeypatch.setattr(settings, "save", lambda data: saved.append(data))
    assert Api().pick_folder() == "C:/picked"
    assert saved == [{"folder": "C:/picked"}]


def test_pick_folder_cancelled_changes_nothing(monkeypatch):
    saved = []
    monkeypatch.setattr(api_module.webview, "windows", [FakeWindow(None)])
    monkeypatch.setattr(settings, "save", lambda data: saved.append(data))
    assert Api().pick_folder() is None
    assert saved == []
