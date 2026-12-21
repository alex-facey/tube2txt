from tube2txt.core import fetcher


def entry(video_id, title="A title", **extra):
    return {"id": video_id, "title": title, **extra}


def test_to_video_keeps_the_fields_we_use():
    video = fetcher.to_video(entry("abc", duration=61, upload_date="20240102", channel="Chan"))
    assert video == {
        "id": "abc",
        "title": "A title",
        "url": "https://www.youtube.com/watch?v=abc",
        "duration": 61,
        "date": "20240102",
        "channel": "Chan",
        "live_status": None,
        "short": False,
    }


def test_to_video_uses_the_entry_url_when_there_is_one():
    video = fetcher.to_video(entry("abc", url="https://www.youtube.com/watch?v=abc&x=1"))
    assert video["url"] == "https://www.youtube.com/watch?v=abc&x=1"


def test_to_video_falls_back_to_id_when_title_is_missing():
    assert fetcher.to_video({"id": "abc", "title": None})["title"] == "abc"


def test_to_video_skips_entries_without_an_id():
    assert fetcher.to_video({"title": "no id"}) is None


def test_flatten_opens_nested_channel_tabs():
    entries = [
        {"_type": "playlist", "entries": [entry("v1"), entry("v2")]},
        {"_type": "playlist", "entries": [entry("s1")]},
    ]
    assert [v["id"] for v in fetcher.flatten(entries)] == ["v1", "v2", "s1"]


def test_flatten_skips_empty_and_broken_entries():
    assert [v["id"] for v in fetcher.flatten([None, {"title": "x"}, entry("ok")])] == ["ok"]


def test_unique_keeps_the_first_copy_of_each_video():
    videos = [{"id": "a", "title": "first"}, {"id": "b"}, {"id": "a", "title": "second"}]
    result = fetcher.unique(videos)
    assert [v["id"] for v in result] == ["a", "b"]
    assert result[0]["title"] == "first"


def test_fetch_videos_single_video(monkeypatch):
    info = entry("abc", duration=10, channel="Chan")
    monkeypatch.setattr(fetcher.yt_dlp, "YoutubeDL", fake_ydl(info))
    result = fetcher.fetch_videos("https://youtu.be/abc")
    assert result["kind"] == "Video"
    assert result["name"] == "Chan"
    assert len(result["videos"]) == 1


def test_fetch_videos_playlist(monkeypatch):
    info = {"title": "My list", "entries": [entry("a"), entry("b")]}
    monkeypatch.setattr(fetcher.yt_dlp, "YoutubeDL", fake_ydl(info))
    result = fetcher.fetch_videos("https://youtube.com/playlist?list=x")
    assert (result["kind"], result["name"]) == ("Playlist", "My list")
    assert len(result["videos"]) == 2


def test_fetch_videos_channel_with_tabs(monkeypatch):
    info = {
        "title": "Chan - Page",
        "channel": "Chan",
        "entries": [
            {"_type": "playlist", "entries": [entry("a"), entry("b")]},
            {"_type": "playlist", "entries": [entry("b"), entry("c")]},
        ],
    }
    monkeypatch.setattr(fetcher.yt_dlp, "YoutubeDL", fake_ydl(info))
    result = fetcher.fetch_videos("https://youtube.com/@chan")
    assert (result["kind"], result["name"]) == ("Channel", "Chan")
    assert [v["id"] for v in result["videos"]] == ["a", "b", "c"]


def fake_ydl(info):
    class FakeYoutubeDL:
        def __init__(self, options):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def extract_info(self, link, download=False):
            return info

    return FakeYoutubeDL


def test_marks_shorts_and_keeps_the_live_status():
    short = fetcher.to_video({"id": "a", "url": "https://www.youtube.com/shorts/a"})
    stream = fetcher.to_video({"id": "b", "live_status": "was_live"})
    assert short["short"] is True
    assert (stream["short"], stream["live_status"]) == (False, "was_live")


def test_a_limit_is_passed_to_yt_dlp(monkeypatch):
    seen = []
    fake = fake_ydl({"title": "x", "channel_id": "UC1", "entries": []})
    monkeypatch.setattr(fetcher.yt_dlp, "YoutubeDL", lambda options: seen.append(options) or fake(options))
    assert fetcher.fetch_videos("https://youtube.com/@chan", 50)["channel_id"] == "UC1"
    fetcher.fetch_videos("https://youtube.com/@chan")
    assert seen[0]["playlistend"] == 50
    assert "playlistend" not in seen[1]