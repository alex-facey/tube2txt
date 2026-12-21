import yt_dlp


def to_video(entry):
    video_id = entry.get("id")
    if not video_id:
        return None
    url = entry.get("url") or f"https://www.youtube.com/watch?v={video_id}"
    return {
        "id": video_id,
        "title": entry.get("title") or video_id,
        "url": url,
        "duration": entry.get("duration"),
        "date": entry.get("upload_date"),
        "channel": entry.get("channel") or entry.get("uploader"),
        "live_status": entry.get("live_status"),
        # marks a video as a short if its link contins /shorts/ or youtube labels it as one
        "short": "/shorts/" in url or entry.get("media_type") == "short",
    }

#a channel comes back as tabs (Videos, Shorts, Live), each holding its own videos, so we open them into one list.
def flatten(entries):
    videos = []
    for entry in entries:
        if not entry:
            continue
        if entry.get("_type") == "playlist" or "entries" in entry:
            videos.extend(flatten(entry["entries"]))
        else:
            video = to_video(entry)
            if video:
                videos.append(video)
    return videos


def unique(videos):
    seen = set()
    result = []
    for video in videos:
        if video["id"] not in seen:
            seen.add(video["id"])
            result.append(video)
    return result

# the wuick video list has no upload dates, so one video has to be asked baout separately
def fetch_details(video_id):
    options = {"quiet": True, "no_warnings": True, "skip_download": True}
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False, process=False)
    return {
        "date": info.get("upload_date"),
        "channel": info.get("channel") or info.get("uploader"),
        "duration": info.get("duration"),
        "live_status": info.get("live_status"),
        "short": info.get("media_type") == "short",
    }


# extractflat lists the videos without opening each one.
# has_tabs means: "an entry has its own list of videos"
def fetch_videos(link, limit=None):
    options = {
        "extract_flat": "in_playlist",
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    if limit:
        options["playlistend"] = limit
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(link, download=False)

    if "entries" in info:
        entries = list(info["entries"])
        has_tabs = any(entry and "entries" in entry for entry in entries)
        kind = "Channel" if has_tabs else "Playlist"
        videos = unique(flatten(entries))
        name = info.get("channel") if has_tabs else info.get("title")
        name = name or info.get("title") or "Videos"
        if has_tabs:
            videos = [{**video, "channel": video["channel"] or name} for video in videos]
    else:
        kind = "Video"
        videos = [to_video(info)]
        name = info.get("channel") or info.get("uploader") or "Video"

    return {"kind": kind, "name": name, "videos": videos, "channel": info.get("channel"), "channel_id": info.get("channel_id")}
