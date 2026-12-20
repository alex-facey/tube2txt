from tube2txt.core import settings


def test_missing_file_gives_defaults(tmp_path):
    assert settings.load(tmp_path / "none.json") == settings.DEFAULTS


def test_save_then_load_round_trips(tmp_path):
    path = tmp_path / "sub" / "settings.json"
    settings.save({"folder": "C:/Transcripts"}, path)
    assert settings.load(path)["folder"] == "C:/Transcripts"


def test_broken_file_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{ not json", encoding="utf-8")
    assert settings.load(path) == settings.DEFAULTS


def test_file_that_is_not_an_object_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("[1, 2]", encoding="utf-8")
    assert settings.load(path) == settings.DEFAULTS


def test_missing_keys_are_filled_with_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"extra": 1}', encoding="utf-8")
    assert settings.load(path) == {**settings.DEFAULTS, "extra": 1}


def test_clean_options_keeps_valid_choices():
    chosen = {"format": "srt", "template": " {date} {title} ", "header": True, "clean": True, "merge": True}
    assert settings.clean_options(chosen) == {**chosen, "template": "{date} {title}"}


def test_clean_options_replaces_bad_values_with_the_defaults():
    assert settings.clean_options({"format": "exe", "template": "  "}) == {"format": "txt", "template": "{title}", "header": False, "clean": False, "merge": False}
