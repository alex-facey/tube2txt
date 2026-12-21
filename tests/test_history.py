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
