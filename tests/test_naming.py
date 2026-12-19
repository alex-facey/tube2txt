from tube2txt.core import naming


def test_safe_name_removes_characters_windows_forbids():
    assert naming.safe_name('What is A/B testing? "Part 1": <fast>') == "What is AB testing Part 1 fast"


def test_safe_name_trims_spaces_and_dots():
    assert naming.safe_name("  Hello.  ") == "Hello"


def test_safe_name_never_returns_empty_or_reserved():
    assert naming.safe_name("???") == "video"
    assert naming.safe_name("CON") == "video CON"


def test_safe_name_limits_length():
    assert len(naming.safe_name("a" * 500)) <= 120


def test_fill_splits_folders_and_fills_the_blanks():
    video = {"id": "x", "title": "Zoo", "channel": "jawed", "date": "20050424"}
    assert naming.fill("{channel}/{date} - {title}", video) == ["jawed", "2005-04-24 - Zoo"]


def test_a_slash_inside_a_title_does_not_make_a_folder():
    assert naming.fill("{title}", {"title": "A/B"}) == ["AB"]


def test_a_template_cannot_leave_the_chosen_folder():
    assert ".." not in naming.fill("../../{title}", {"title": ".."})
    assert naming.fill("C:/{title}", {"title": "T"}) == ["C", "T"]


def test_braces_in_a_title_are_left_alone():
    assert naming.fill("{title}", {"title": "{date}"}) == ["{date}"]


def test_preview_uses_placeholders_for_unknown_details():
    assert naming.preview("{channel} {date}", {}, "txt") == "Channel YYYY-MM-DD.txt"


def test_free_path_adds_the_id_when_the_name_is_taken(tmp_path):
    (tmp_path / "Title.txt").write_text("old", encoding="utf-8")
    assert naming.free_path(tmp_path, ["Title"], "txt", "abc").name == "Title [abc].txt"
