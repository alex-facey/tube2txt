from tube2txt.core import filters


def test_no_options_keeps_everything():
    assert filters.reason({"short": True, "live_status": "was_live", "duration": 5}, {}) is None


def test_skips_shorts_and_livestreams_when_asked():
    assert filters.reason({"short": True}, {"skip_shorts": True}) == "Short"
    assert filters.reason({"live_status": "was_live"}, {"skip_live": True}) == "livestream"
    assert filters.reason({"live_status": "not_live"}, {"skip_live": True}) is None


def test_length_limits_are_in_minutes_and_include_the_edges():
    options = {"min_minutes": 2, "max_minutes": 10}
    assert filters.reason({"duration": 119}, options) == "too short"
    assert filters.reason({"duration": 120}, options) is None
    assert filters.reason({"duration": 600}, options) is None
    assert filters.reason({"duration": 601}, options) == "too long"


def test_date_range_includes_both_ends():
    options = {"after": "2026-01-10", "before": "2026-01-20"}
    assert filters.reason({"date": "20260109"}, options) == "too old"
    assert filters.reason({"date": "20260110"}, options) is None
    assert filters.reason({"date": "20260120"}, options) is None
    assert filters.reason({"date": "20260121"}, options) == "too new"


def test_unknown_length_and_date_are_kept():
    assert filters.reason({}, {"min_minutes": 5, "after": "2026-01-01"}) is None


def test_looks_up_only_what_is_missing():
    assert filters.needs_lookup({}, {"after": "2026-01-01"})
    assert not filters.needs_lookup({"date": "20260101"}, {"after": "2026-01-01"})
    assert filters.needs_lookup({}, {"max_minutes": 5})
    assert not filters.needs_lookup({"duration": 60}, {"max_minutes": 5})
    assert not filters.needs_lookup({}, {})


def test_only_brief_videos_are_checked_for_being_shorts():
    options = {"skip_shorts": True}
    assert filters.needs_lookup({"duration": 180}, options)
    assert not filters.needs_lookup({"duration": 181}, options)
    assert not filters.needs_lookup({"duration": 30, "short": True}, options)
