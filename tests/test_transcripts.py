import pytest

from tube2txt.core import transcripts
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled, VideoUnavailable


def snippet(text):
    return {"text": text, "start": 0, "duration": 1}


class FakeSnippet:
    def __init__(self, text):
        self.text = text
        self.start = 1.5
        self.duration = 2.0


def fake_api(result=None, error=None):
    class FakeApi:
        def fetch(self, video_id):
            if error:
                raise error
            return result

    return FakeApi


def test_to_text_puts_one_snippet_per_line():
    assert transcripts.to_text([snippet("hello"), snippet("world")]) == "hello\nworld"


def test_to_text_joins_broken_lines_and_drops_empty_ones():
    snippets = [snippet("a\nsplit line"), snippet("  "), snippet(" end ")]
    assert transcripts.to_text(snippets) == "a split line\nend"


def test_get_transcript_turns_snippets_into_plain_dicts(monkeypatch):
    monkeypatch.setattr(transcripts, "YouTubeTranscriptApi", fake_api(result=[FakeSnippet("hi")]))
    assert transcripts.get_transcript("abc") == [{"text": "hi", "start": 1.5, "duration": 2.0}]


@pytest.mark.parametrize("error_class", [TranscriptsDisabled, NoTranscriptFound])
def test_missing_captions_become_no_captions(monkeypatch, error_class):
    error = error_class.__new__(error_class)
    monkeypatch.setattr(transcripts, "YouTubeTranscriptApi", fake_api(error=error))
    with pytest.raises(transcripts.NoCaptions):
        transcripts.get_transcript("abc")


def test_other_errors_are_not_hidden(monkeypatch):
    error = VideoUnavailable.__new__(VideoUnavailable)
    monkeypatch.setattr(transcripts, "YouTubeTranscriptApi", fake_api(error=error))
    with pytest.raises(VideoUnavailable):
        transcripts.get_transcript("abc")
