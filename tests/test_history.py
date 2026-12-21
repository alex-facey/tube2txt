from tube2txt.core import history


def test_missing_or_damaged_history_is_empty(tmp_path):
    path = tmp_path / "history.json"
    assert history.load(path) == set()
    path.write_text("not json", encoding="utf-8")
    assert history.load(path) == set()


def test_added_ids_are_remembered(tmp_path):
    path = tmp_path / "new" / "history.json"
    history.add(["a"], path)
    history.add(["b", "a"], path)
    assert history.load(path) == {"a", "b"}


def test_clear_forgets_everything(tmp_path):
    path = tmp_path / "history.json"
    history.add(["a"], path)
    history.clear(path)
    history.clear(path)
    assert history.load(path) == set()


def test_each_video_keeps_its_title_channel_and_time(tmp_path):
    path = tmp_path / "history.json"
    history.add([{"id": "a", "title": "First", "channel": "Chan", "file": "First.txt"}], path)
    history.add([{"id": "a", "title": "Again"}, {"id": "b", "title": None}], path)
    entries = history.entries(path)
    assert [(e["id"], e["title"], e["channel"]) for e in entries] == [("a", "First", "Chan"), ("b", "b", "")]
    assert all(len(e["saved"]) == 16 for e in entries)


def test_an_old_list_of_ids_still_loads(tmp_path):
    path = tmp_path / "history.json"
    path.write_text('["a", "b", 3, {"title": "no id"}]', encoding="utf-8")
    assert history.load(path) == {"a", "b"}
    assert history.entries(path)[0] == {"id": "a", "title": "a", "channel": "", "saved": ""}
