import pytest

from tube2txt.core import runner, transcripts


def test_safe_name_removes_characters_windows_forbids():
    assert runner.safe_name('What is A/B testing? "Part 1": <fast>') == "What is AB testing Part 1 fast"


def test_safe_name_trims_spaces_and_dots():
    assert runner.safe_name("  Hello.  ") == "Hello"


def test_safe_name_never_returns_empty_or_reserved():
    assert runner.safe_name("???") == "video"
    assert runner.safe_name("CON") == "video CON"


def test_safe_name_limits_length():
    assert len(runner.safe_name("a" * 500)) <= 120


def test_free_path_adds_the_id_when_the_name_is_taken(tmp_path):
    (tmp_path / "Title.txt").write_text("old", encoding="utf-8")
    assert runner.free_path(tmp_path, "Title", "abc").name == "Title [abc].txt"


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
