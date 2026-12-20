from tube2txt.core import cleaner


def lines(*texts):
    return [{"text": text, "start": index, "duration": 1} for index, text in enumerate(texts)]


def texts(snippets):
    return [snippet["text"] for snippet in cleaner.clean(snippets)]


def test_removes_sound_tags_and_music_notes():
    assert texts(lines("[Music]", "hello [Applause] there", "\u266a la la \u266a")) == ["hello there", "la la"]


def test_keeps_repeated_lines():
    assert texts(lines("yes", "Yes", "[Music]", "yes", "no", "yes")) == ["yes", "Yes", "yes", "no", "yes"]


def test_leaves_the_original_captions_alone():
    original = lines("[Music] hi")
    cleaner.clean(original)
    assert original[0]["text"] == "[Music] hi"
