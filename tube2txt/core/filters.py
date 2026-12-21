# holds the rules for skipping videos
# it has no ui code, can tbe tested on its own

LIVE = {"is_live", "is_upcoming", "was_live", "post_live"}
SHORT_LIMIT = 180

# decides if a video is skipped, it returns the reason rather than true or false so the app can you tell you why 
# If youtube gives no date or length, the video is kept
def reason(video, options):
    if options.get("skip_shorts") and video.get("short"):
        return "Short"
    if options.get("skip_live") and video.get("live_status") in LIVE:
        return "livestream"
    duration = video.get("duration")
    if duration:
        if options.get("min_minutes") and duration < options["min_minutes"] * 60:
            return "too short"
        if options.get("max_minutes") and duration > options["max_minutes"] * 60:
            return "too long"
    date = video.get("date")
    if date:
        if options.get("after") and date < options["after"].replace("-", ""):
            return "too old"
        if options.get("before") and date > options["before"].replace("-", ""):
            return "too new"
    return None

# decides wether to ask youtube about one video
#  lookups are slow so it only asks when a filter is missing information
#  shorts are max 3 minutes and dont need the shorts check
def needs_lookup(video, options):
    duration = video.get("duration")
    if (options.get("after") or options.get("before")) and not video.get("date"):
        return True
    if (options.get("min_minutes") or options.get("max_minutes")) and not duration:
        return True
    if options.get("skip_shorts") and not video.get("short"):
        return not duration or duration <= SHORT_LIMIT
    return False
