import threading

import pytest

from tube2txt.core import history, transcripts, watcher


def video(video_id, **extra):
    return {"id": video_id, "title": f"Video {video_id}", "url": "", "duration": 60, "date": None, "channel": None, "live_status": None, "short": False, **extra}


def fetch_of(*videos, channel_id="UC1", name="Chan"):
    return lambda link, limit: {"name": name, "channel": name, "channel_id": channel_id, "videos": list(videos)}


@pytest.fixture
def files(tmp_path):
    return {"path": tmp_path / "watchlist.json", "history_path": tmp_path / "history.json"}


@pytest.fixture(autouse=True)
def captions(monkeypatch):
    lines = {}

    def get(video_id):
        if lines.get(video_id) == "none":
            raise transcripts.NoCaptions()
        return [{"text": "hello", "start": 0, "duration": 1}]

    run = watcher.runner.run
    monkeypatch.setattr(watcher.runner, "run", lambda *args, **options: run(*args, get_transcript=get, **options))
    return lines


def check(tmp_path, files, fetch, options=None, **extra):
    return watcher.check(tmp_path / "out", options or {}, fetch=fetch, run=watcher.runner.run, delay=0, **files, **extra)


@pytest.mark.parametrize("link", ["youtube.com/@name", "https://www.youtube.com/@name/videos", "http://m.youtube.com/@name?x=1", " youtube.com/@name/ "])
def test_channel_links_are_tidied(link):
    assert watcher.channel_link(link) == "https://www.youtube.com/@name"


@pytest.mark.parametrize("link", ["", None, "youtube.com/watch?v=abc", "youtube.com/playlist?list=x", "example.com/@name", "https://evil.com/youtube.com/@name"])
def test_other_links_are_refused(link, files):
    assert watcher.channel_link(link) is None
    with pytest.raises(watcher.WatchError):
        watcher.add(link, files["path"], fetch_of())


def test_missing_or_damaged_watchlist_is_empty(files):
    empty = {"channels": [], "last_check": None}
    assert watcher.load(files["path"]) == empty
    for text in ("not json", "[]", '{"channels": 3}', '{"channels": [{"id": "a"}]}'):
        files["path"].write_text(text, encoding="utf-8")
        assert watcher.load(files["path"]) == empty


def test_the_same_channel_cannot_be_added_twice(files):
    watcher.add("youtube.com/@name", files["path"], fetch_of())
    with pytest.raises(watcher.WatchError):
        watcher.add("youtube.com/channel/UC1", files["path"], fetch_of())
    assert len(watcher.load(files["path"])["channels"]) == 1


def test_remove_forgets_only_that_channel(files):
    watcher.add("youtube.com/@a", files["path"], fetch_of(channel_id="UCa"))
    watcher.add("youtube.com/@b", files["path"], fetch_of(channel_id="UCb"))
    watcher.remove("UCa", files["path"])
    assert [item["id"] for item in watcher.load(files["path"])["channels"]] == ["UCb"]


def test_only_uploads_after_adding_are_saved(tmp_path, files):
    watcher.add("youtube.com/@name", files["path"], fetch_of(video("old")))
    result = check(tmp_path, files, fetch_of(video("new"), video("old")))
    assert result["saved"] == 1
    assert [path.name for path in (tmp_path / "out").iterdir()] == ["Video new.txt"]
    assert history.load(files["history_path"]) == {"new"}
    assert watcher.load(files["path"])["last_check"]["saved"] == 1
    assert check(tmp_path, files, fetch_of(video("new"), video("old")))["saved"] == 0


def test_a_video_without_captions_is_tried_again(tmp_path, files, captions):
    watcher.add("youtube.com/@name", files["path"], fetch_of())
    captions["new"] = "none"
    assert check(tmp_path, files, fetch_of(video("new")))["saved"] == 0
    captions.clear()
    assert check(tmp_path, files, fetch_of(video("new")))["saved"] == 1


def test_a_skipped_video_is_not_tried_again_but_a_premiere_is(tmp_path, files):
    watcher.add("youtube.com/@name", files["path"], fetch_of())
    check(tmp_path, files, fetch_of(video("short", short=True), video("soon", live_status="is_upcoming")), {"skip_shorts": True, "skip_live": True})
    assert watcher.load(files["path"])["channels"][0]["seen"] == ["short"]


def test_dates_and_merge_are_ignored(tmp_path, files):
    watcher.add("youtube.com/@name", files["path"], fetch_of())
    options = {"before": "2000-01-01", "merge": True}
    check(tmp_path, files, fetch_of(video("a", date="20260101"), video("b", date="20260101")), options)
    assert len(list((tmp_path / "out").iterdir())) == 2


def test_one_broken_channel_does_not_stop_the_others(tmp_path, files):
    watcher.add("youtube.com/@bad", files["path"], fetch_of(channel_id="UCbad"))
    watcher.add("youtube.com/@good", files["path"], fetch_of(channel_id="UCgood"))

    def fetch(link, limit):
        if "bad" in link:
            raise RuntimeError("offline")
        return {"videos": [video("new")]}

    events = []
    result = check(tmp_path, files, fetch, on_channel=events.append)
    assert (result["saved"], result["errors"]) == (1, 1)
    assert [(event["id"], event["state"]) for event in events] == [("UCbad", "checking"), ("UCbad", "error"), ("UCgood", "checking"), ("UCgood", "done")]


def test_a_stopped_check_is_not_recorded(tmp_path, files):
    watcher.add("youtube.com/@name", files["path"], fetch_of())
    stop = threading.Event()
    stop.set()
    assert check(tmp_path, files, fetch_of(video("new")), stop_event=stop)["stopped"] is True
    assert watcher.load(files["path"])["last_check"] is None
