import threading

from tube2txt.api import Api
from tube2txt import api as api_module
from tube2txt.core import fetcher, runner, settings, watcher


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


class RecordingWindow:
    def __init__(self):
        self.scripts = []

    def evaluate_js(self, script):
        self.scripts.append(script)


def start_and_wait(monkeypatch, fake_run):
    window = RecordingWindow()
    monkeypatch.setattr(api_module.webview, "windows", [window])
    monkeypatch.setattr(runner, "run", fake_run)
    api = Api()
    started = api.start_download([{"id": "a", "title": "T"}], "C:/out")
    api._thread.join(timeout=5)
    return started, window.scripts


def test_download_pushes_progress_then_the_result(monkeypatch):
    def fake_run(videos, folder, on_progress, stop_event, delay, options, name, **history_options):
        on_progress({"done": 1})
        return {"saved": [1]}

    started, scripts = start_and_wait(monkeypatch, fake_run)
    assert started == {"ok": True}
    assert scripts == ['onProgress({"done": 1})', 'onDone({"ok": true, "saved": [1]})']


def test_download_turns_a_folder_error_into_a_friendly_message(monkeypatch):
    def cannot_write(videos, folder, **options):
        raise PermissionError("denied")

    _, scripts = start_and_wait(monkeypatch, cannot_write)
    assert '"ok": false' in scripts[-1]
    assert "folder" in scripts[-1]


def test_an_unexpected_error_still_tells_the_page_it_is_done(monkeypatch):
    def boom(videos, folder, **options):
        raise KeyError("x")

    _, scripts = start_and_wait(monkeypatch, boom)
    assert scripts[-1].startswith("onDone(")
    assert "KeyError" in scripts[-1]


def test_only_one_download_runs_at_a_time(monkeypatch):
    release = threading.Event()

    def slow_run(videos, folder, **options):
        release.wait(timeout=5)
        return {}

    monkeypatch.setattr(api_module.webview, "windows", [RecordingWindow()])
    monkeypatch.setattr(runner, "run", slow_run)
    api = Api()
    api.start_download([{"id": "a", "title": "T"}], "C:/out")
    second = api.start_download([{"id": "a", "title": "T"}], "C:/out")
    release.set()
    api._thread.join(timeout=5)
    assert second == {"ok": False, "error": "A download is already running."}


def test_stop_download_sets_the_stop_flag():
    api = Api()
    api.stop_download()
    assert api._stop.is_set()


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


def test_preview_name_shows_the_file_for_the_chosen_options():
    options = {"format": "ai", "template": "{channel}/{title}"}
    assert Api().preview_name(options, {"title": "T", "channel": "C"}) == "C/T.md"


def test_save_options_keeps_the_folder(monkeypatch):
    saved = []
    monkeypatch.setattr(settings, "load", lambda: {"folder": "C:/out"})
    monkeypatch.setattr(settings, "save", saved.append)
    Api().save_options({"format": "vtt", "template": "{title}", "header": True})
    assert saved == [{"folder": "C:/out", "format": "vtt", "template": "{title}", "header": True, "clean": False, "merge": False,
        "after": "", "before": "", "min_minutes": 0, "max_minutes": 0, "skip_shorts": False, "skip_live": False, "split_tokens": 150000}]


def test_preview_name_of_a_merged_file_uses_the_playlist_name():
    options = {"format": "md", "merge": True}
    assert Api().preview_name(options, {"title": "T"}, "My: list") == "My list.md"


def test_the_transcripts_stay_in_python_until_the_page_asks(monkeypatch):
    window = RecordingWindow()
    monkeypatch.setattr(api_module.webview, "windows", [window])
    monkeypatch.setattr(runner, "run", lambda videos, folder, **options: {"saved": [1], "combined": "all the text"})
    api = Api()
    api.start_download([{"id": "a", "title": "T"}], "C:/out")
    api._thread.join(timeout=5)
    assert api.get_transcripts() == "all the text"
    assert "all the text" not in window.scripts[-1]


def ready_to_check(monkeypatch, folder="C:/out", channels=(1,)):
    window = RecordingWindow()
    monkeypatch.setattr(api_module.webview, "windows", [window])
    monkeypatch.setattr(settings, "load", lambda: {"folder": folder})
    monkeypatch.setattr(watcher, "load", lambda: {"channels": list(channels), "last_check": None})
    return window


def test_check_pushes_its_events_then_the_result(monkeypatch):
    def fake_check(folder, options, on_channel, on_progress, stop_event):
        on_channel({"id": "a"})
        on_progress({"done": 1})
        return {"saved": 1}

    window = ready_to_check(monkeypatch)
    monkeypatch.setattr(watcher, "check", fake_check)
    api = Api()
    assert api.check_watchlist() == {"ok": True}
    api._thread.join(timeout=5)
    assert window.scripts == ['onChannel({"id": "a"})', 'onWatchProgress({"done": 1})', 'onWatchDone({"ok": true, "saved": 1})']


def test_check_needs_a_channel_and_a_folder(monkeypatch):
    ready_to_check(monkeypatch, channels=())
    assert "channel" in Api().check_watchlist()["error"]
    ready_to_check(monkeypatch, folder="")
    assert "folder" in Api().check_watchlist()["error"]


def test_a_download_waits_for_the_check(monkeypatch):
    release = threading.Event()
    ready_to_check(monkeypatch)
    monkeypatch.setattr(watcher, "check", lambda *args, **options: release.wait(timeout=5) and {})
    api = Api()
    api.check_watchlist()
    second = api.start_download([{"id": "a", "title": "T"}], "C:/out")
    release.set()
    api._thread.join(timeout=5)
    assert second["ok"] is False
    assert "watchlist" in second["error"]


def test_add_channel_turns_problems_into_messages(monkeypatch):
    def offline(link):
        raise RuntimeError("secret stack trace text")

    assert "not a channel link" in Api().add_channel("youtube.com/watch?v=x")["error"]
    monkeypatch.setattr(watcher, "add", offline)
    result = Api().add_channel("youtube.com/@name")
    assert result["ok"] is False
    assert "secret" not in result["error"]


def test_history_is_shown_newest_first(monkeypatch):
    monkeypatch.setattr(api_module.history, "entries", lambda: [{"id": "old"}, {"id": "new"}])
    assert [entry["id"] for entry in Api().history_entries()] == ["new", "old"]
