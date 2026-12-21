import json

from tube2txt.core import formats, tokens


def snippet(text, start=0.0, duration=1.0):
    return {"text": text, "start": start, "duration": duration}


VIDEO = {"title": "Zoo", "channel": "jawed", "date": "20050424", "url": "https://youtu.be/x", "duration": 19}
SNIPPETS = [snippet("hello", 1.2, 3.0), snippet("a < b & c", 2.5, 1.0)]


def test_to_text_puts_one_snippet_per_line():
    assert formats.to_text([snippet("hello"), snippet("world")]) == "hello\nworld"


def test_to_text_joins_broken_lines_and_drops_empty_ones():
    snippets = [snippet("a split\nline"), snippet("   "), snippet("end")]
    assert formats.to_text(snippets) == "a split line\nend"


def test_timestamps_have_hours_and_milliseconds():
    assert formats.timestamp(3725.5, ",") == "01:02:05,500"


def test_srt_numbers_the_lines_and_stops_overlaps():
    assert formats.to_srt(SNIPPETS).startswith("1\n00:00:01,200 --> 00:00:02,500\nhello\n\n2\n")


def test_vtt_has_its_first_line_and_escapes_symbols():
    text = formats.render("vtt", SNIPPETS, VIDEO)
    assert text.startswith("WEBVTT\n")
    assert "00:00:01.200 --> 00:00:02.500" in text
    assert "a &lt; b &amp; c" in text


def test_text_header_lists_the_details():
    text = formats.render("txt", SNIPPETS, VIDEO, header=True)
    assert text.startswith("Title: Zoo\nChannel: jawed\nDate: 2005-04-24\nLink: https://youtu.be/x\nLength: 0:19\n\nhello")


def test_header_skips_details_that_are_unknown():
    assert formats.render("txt", [snippet("hi")], {"title": "T"}, header=True) == "Title: T\n\nhi"


def test_markdown_has_a_heading():
    assert formats.render("md", [snippet("hi")], VIDEO) == "# Zoo\n\nhi"


def test_ai_format_always_has_details_and_flowing_text():
    text = formats.render("ai", [snippet("one"), snippet("two")], VIDEO)
    assert text.startswith("# Zoo\n\nChannel: jawed")
    assert text.endswith("## Transcript\n\none two")


def test_json_keeps_the_timings():
    data = json.loads(formats.render("json", SNIPPETS, VIDEO, header=True))
    assert data["title"] == "Zoo"
    assert data["segments"][0]["start"] == 1.2


def test_clean_json_has_no_timestamps():
    data = json.loads(formats.render("json", [snippet("hi")], VIDEO, clean=True))
    assert data["segments"] == [{"text": "hi"}]


def test_merged_json_is_one_valid_document():
    blocks = [formats.render("json", [snippet("hi")], VIDEO, labelled=True)] * 2
    data = json.loads(formats.merge("json", blocks, "L"))
    assert data["name"] == "L"
    assert [video["title"] for video in data["videos"]] == ["Zoo", "Zoo"]


def test_split_keeps_each_part_under_the_limit_and_videos_whole():
    blocks = ["a" * 40, "b" * 40, "c" * 40]
    parts = formats.split("txt", blocks, "L", 22)
    assert parts == [["a" * 40, "b" * 40], ["c" * 40]]
    assert all(tokens.estimate(formats.merge("txt", part, "L")) <= 22 for part in parts)


def test_a_video_bigger_than_the_limit_gets_a_part_of_its_own():
    assert formats.split("md", ["x" * 400, "y"], "L", 10) == [["x" * 400], ["y"]]


def test_a_merge_that_fits_stays_in_one_part():
    blocks = ['{"title": "A"}', '{"title": "B"}']
    assert formats.split("json", blocks, "L", 1000) == [blocks]
