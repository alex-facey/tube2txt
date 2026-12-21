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
    chosen = {"format": "srt", "template": " {date} {title} ", "header": True, "clean": True, "merge": True,
              "after": "2026-01-02", "before": "2026-02-03", "min_minutes": 2, "max_minutes": 30, "skip_shorts": True, "skip_live": True, "split_tokens": 50000}
    assert settings.clean_options(chosen) == {**chosen, "template": "{date} {title}"}


def test_clean_options_replaces_bad_values_with_the_defaults():
    assert settings.clean_options({"format": "exe", "template": "  "}) == {"format": "txt", "template": "{title}", "header": False, "clean": False, "merge": False,
        "after": "", "before": "", "min_minutes": 0, "max_minutes": 0, "skip_shorts": False, "skip_live": False, "split_tokens": 150000}


def test_bad_filter_values_mean_no_filter():
    chosen = settings.clean_options({"after": "yesterday", "min_minutes": "abc", "max_minutes": -5})
    assert (chosen["after"], chosen["min_minutes"], chosen["max_minutes"]) == ("", 0, 0)


def test_minutes_typed_in_the_page_become_numbers():
    assert settings.clean_options({"min_minutes": "5"})["min_minutes"] == 5


def test_a_bad_token_limit_means_the_default():
    for value in ("abc", 0, -5, None):
        assert settings.clean_options({"split_tokens": value})["split_tokens"] == 150000
    assert settings.clean_options({"split_tokens": "32000"})["split_tokens"] == 32000
