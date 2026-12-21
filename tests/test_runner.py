import threading

import pytest

from tube2txt.core import runner, transcripts


def video(video_id, title):
    return {"id": video_id, "title": title}


def fake_get(video_id):
    if video_id == "nocap":
        raise transcripts.NoCaptions(video_id)
    if video_id == "boom":
        raise RuntimeError("network")
    return [{"text": f"text of {video_id}", "start": 0, "duration": 1}]


def test_run_sorts_videos_into_saved_no_captions_and_failed(tmp_path):
    videos = [video("ok", "Good one"), video("nocap", "Silent"), video("boom", "Broken")]
    result = runner.run(videos, tmp_path, get_transcript=fake_get)
    assert [v["id"] for v in result["saved"]] == ["ok"]
    assert [v["id"] for v in result["no_captions"]] == ["nocap"]
    assert result["failed"][0]["id"] == "boom"
    assert result["failed"][0]["reason"] == "RuntimeError"


def test_run_writes_the_transcript_text_to_a_txt_file(tmp_path):
    runner.run([video("ok", "Good one")], tmp_path, get_transcript=fake_get)
    assert (tmp_path / "Good one.txt").read_text(encoding="utf-8") == "text of ok"


def test_run_creates_the_folder_if_it_does_not_exist(tmp_path):
    target = tmp_path / "new" / "folder"
    runner.run([video("ok", "T")], target, get_transcript=fake_get)
    assert (target / "T.txt").exists()


def test_run_writes_no_file_for_videos_without_captions(tmp_path):
    runner.run([video("nocap", "Silent")], tmp_path, get_transcript=fake_get)
    assert list(tmp_path.iterdir()) == []


def test_two_videos_with_the_same_title_do_not_overwrite_each_other(tmp_path):
    result = runner.run([video("a", "Same"), video("b", "Same")], tmp_path, get_transcript=fake_get)
    assert sorted(v["file"] for v in result["saved"]) == ["Same [b].txt", "Same.txt"]


class RecordingStop(threading.Event):
    def __init__(self):
        super().__init__()
        self.waits = []

    def wait(self, timeout=None):
        self.waits.append(timeout)
        return self.is_set()


def test_run_reports_progress_after_every_video(tmp_path):
    events = []
    videos = [video("ok", "A"), video("nocap", "B"), video("boom", "C")]
    runner.run(videos, tmp_path, get_transcript=fake_get, on_progress=events.append)
    assert [(e["done"], e["total"], e["title"], e["status"]) for e in events] == [
        (1, 3, "A", "saved"),
        (2, 3, "B", "no_captions"),
        (3, 3, "C", "failed"),
    ]
    assert events[2]["reason"] == "RuntimeError"


def test_run_waits_between_videos_but_not_before_the_first_or_after_the_last(tmp_path):
    stop = RecordingStop()
    videos = [video("a", "A"), video("b", "B"), video("c", "C")]
    runner.run(videos, tmp_path, get_transcript=fake_get, stop_event=stop, delay=1.5)
    assert stop.waits == [1.5, 1.5]


def test_stop_ends_the_loop_after_the_current_video(tmp_path):
    stop = threading.Event()
    videos = [video("a", "A"), video("b", "B"), video("c", "C")]
    result = runner.run(videos, tmp_path, get_transcript=fake_get, on_progress=lambda e: stop.set(), stop_event=stop)
    assert [v["id"] for v in result["saved"]] == ["a"]
    assert result["stopped"] is True


def test_a_run_that_finishes_is_not_marked_stopped(tmp_path):
    result = runner.run([video("a", "A")], tmp_path, get_transcript=fake_get)
    assert result["stopped"] is False


def test_run_uses_the_chosen_format_and_name_template(tmp_path):
    options = {"format": "srt", "template": "Subs/{title}"}
    result = runner.run([video("ok", "A")], tmp_path, get_transcript=fake_get, options=options)
    assert result["saved"][0]["file"] == "Subs/A.srt"
    assert (tmp_path / "Subs" / "A.srt").read_text(encoding="utf-8").startswith("1\n00:00:00,000")


def test_run_looks_up_details_only_when_they_are_needed(tmp_path):
    asked = []
    runner.run([video("ok", "A")], tmp_path, get_transcript=fake_get, get_details=asked.append)
    assert asked == []


def test_run_puts_the_looked_up_date_in_the_file_name(tmp_path):
    result = runner.run(
        [video("ok", "A")], tmp_path, get_transcript=fake_get,
        options={"template": "{date} {title}"},
        get_details=lambda video_id: {"date": "20050424", "channel": None},
    )
    assert result["saved"][0]["file"] == "2005-04-24 A.txt"


def test_run_still_saves_when_the_details_lookup_fails(tmp_path):
    def broken(video_id):
        raise RuntimeError("offline")

    events = []
    result = runner.run(
        [video("ok", "A")], tmp_path, get_transcript=fake_get,
        options={"format": "ai"}, get_details=broken, on_progress=events.append,
    )
    assert len(result["saved"]) == 1
    assert events[0]["reason"] == "no date or channel"


def test_run_counts_the_tokens_of_each_file(tmp_path):
    result = runner.run([video("ok", "A")], tmp_path, get_transcript=fake_get)
    assert result["saved"][0]["tokens"] == 3


def test_merge_writes_one_file_with_every_title(tmp_path):
    videos = [video("a", "First"), video("b", "Second")]
    result = runner.run(videos, tmp_path, get_transcript=fake_get, options={"merge": True}, name="My list")
    assert [p.name for p in tmp_path.iterdir()] == ["My list.txt"]
    assert (tmp_path / "My list.txt").read_text(encoding="utf-8") == "First\n\ntext of a\n\n\nSecond\n\ntext of b"
    assert result["merged"] == [{"file": "My list.txt", "tokens": 9}]
    assert result["merged"][0]["tokens"] > result["saved"][0]["tokens"]


def test_merge_is_ignored_for_subtitle_formats(tmp_path):
    result = runner.run([video("a", "A")], tmp_path, get_transcript=fake_get, options={"format": "srt", "merge": True})
    assert result["merged"] is None
    assert (tmp_path / "A.srt").exists()


def test_stopping_a_merge_still_writes_what_was_collected(tmp_path):
    stop = threading.Event()
    runner.run(
        [video("a", "A"), video("b", "B")], tmp_path, get_transcript=fake_get,
        options={"merge": True}, stop_event=stop, on_progress=lambda e: stop.set(), name="L",
    )
    assert (tmp_path / "L.txt").read_text(encoding="utf-8") == "A\n\ntext of a"


def test_nothing_saved_means_no_merged_file(tmp_path):
    result = runner.run([video("nocap", "S")], tmp_path, get_transcript=fake_get, options={"merge": True})
    assert result["merged"] is None
    assert list(tmp_path.iterdir()) == []


def test_separate_files_can_still_be_copied_as_one_block(tmp_path):
    result = runner.run([video("a", "A"), video("b", "B")], tmp_path, get_transcript=fake_get)
    assert result["combined"] == "A\n\ntext of a\n\n\nB\n\ntext of b"
    assert (tmp_path / "A.txt").read_text(encoding="utf-8") == "text of a"


def test_clean_mode_is_applied_to_the_file(tmp_path):
    def noisy(video_id):
        return [{"text": text, "start": 0, "duration": 1} for text in ["[Music]", "hi", "hi"]]

    runner.run([video("a", "A")], tmp_path, get_transcript=noisy, options={"clean": True})
    assert (tmp_path / "A.txt").read_text(encoding="utf-8") == "hi\nhi"


def words(video_id):
    return [{"text": "hi", "start": 0, "duration": 1}]


def test_downloaded_videos_are_skipped_and_new_ones_recorded(tmp_path):
    recorded = []
    result = runner.run([video("a", "A"), video("b", "B")], tmp_path, get_transcript=words, downloaded={"a"}, on_saved=lambda saved: recorded.extend(item["id"] for item in saved))
    assert [item["reason"] for item in result["skipped"]] == ["already downloaded"]
    assert recorded == ["b"]
    assert result["stopped"] is False
    assert not (tmp_path / "A.txt").exists()


def test_a_merged_download_is_recorded_after_the_file_is_written(tmp_path):
    recorded = []

    def record(saved):
        assert list(tmp_path.glob("*.txt"))
        recorded.extend(item["id"] for item in saved)

    runner.run([video("a", "A"), video("b", "B")], tmp_path, get_transcript=words, options={"merge": True}, on_saved=record)
    assert recorded == ["a", "b"]


def test_a_date_filter_looks_the_video_up_before_fetching_captions(tmp_path):
    fetched = []

    def transcript(video_id):
        fetched.append(video_id)
        return words(video_id)

    dates = {"a": "20250101", "b": "20260601"}
    result = runner.run(
        [video("a", "A"), video("b", "B")], tmp_path, get_transcript=transcript,
        options={"after": "2026-01-01"}, get_details=lambda video_id: {"date": dates[video_id]},
    )
    assert fetched == ["b"]
    assert [item["reason"] for item in result["skipped"]] == ["too old"]


def test_a_failed_filter_lookup_keeps_the_video(tmp_path):
    def broken(video_id):
        raise RuntimeError

    result = runner.run([video("a", "A")], tmp_path, get_transcript=words, options={"after": "2026-01-01"}, get_details=broken)
    assert len(result["saved"]) == 1


def test_a_big_merge_is_split_into_numbered_parts(tmp_path):
    videos = [video("a", "A"), video("b", "B"), video("c", "C")]
    recorded = []
    result = runner.run(videos, tmp_path, get_transcript=fake_get, options={"merge": True, "split_tokens": 8}, name="L", on_saved=lambda saved: recorded.extend(item["id"] for item in saved))
    assert [part["file"] for part in result["merged"]] == ["L (part 1).txt", "L (part 2).txt"]
    assert (tmp_path / "L (part 1).txt").read_text(encoding="utf-8") == "A\n\ntext of a\n\n\nB\n\ntext of b"
    assert (tmp_path / "L (part 2).txt").read_text(encoding="utf-8") == "C\n\ntext of c"
    assert recorded == ["a", "b", "c"]
