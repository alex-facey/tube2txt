from tube2txt.core import settings


def test_missing_file_gives_defaults(tmp_path):
    assert settings.load(tmp_path / "none.json") == {"folder": ""}


def test_save_then_load_round_trips(tmp_path):
    path = tmp_path / "sub" / "settings.json"
    settings.save({"folder": "C:/Transcripts"}, path)
    assert settings.load(path)["folder"] == "C:/Transcripts"


def test_broken_file_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{ not json", encoding="utf-8")
    assert settings.load(path) == {"folder": ""}


def test_file_that_is_not_an_object_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("[1, 2]", encoding="utf-8")
    assert settings.load(path) == {"folder": ""}


def test_missing_keys_are_filled_with_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"extra": 1}', encoding="utf-8")
    assert settings.load(path) == {"folder": "", "extra": 1}
