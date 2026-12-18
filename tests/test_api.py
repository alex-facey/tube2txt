from tube2txt.api import Api
from tube2txt.core import fetcher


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
