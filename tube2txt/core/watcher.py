# keeps the list of watched channels and checks them for new uplaods
# it has no UI code so the app and the daily check can both use it
import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path

from tube2txt.core import fetcher, history, runner, settings

CHECK_LIMIT = 50
KNOWN_LIMIT = 150
CHANNEL_LINK = re.compile(r"(?:https?://)?(?:(?:www|m)\.)?youtube\.com/(@[^/?#\s]+|(?:channel|c|user)/[^/?#\s]+)", re.IGNORECASE)
LOCK = threading.Lock()


class WatchError(Exception):
    pass


def default_path():
    return settings.default_path().with_name("watchlist.json")


def channel_link(link):
    match = CHANNEL_LINK.match((link or "").strip())
    return f"https://www.youtube.com/{match.group(1)}" if match else None


def is_channel(item):
    return isinstance(item, dict) and all(isinstance(item.get(key), str) for key in ("id", "name", "link")) and isinstance(item.get("seen"), list)


def load(path=None):
    path = Path(path) if path else default_path()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    if not isinstance(saved, dict):
        saved = {}
    channels = saved.get("channels")
    last_check = saved.get("last_check")
    return {
        "channels": [item for item in channels if is_channel(item)] if isinstance(channels, list) else [],
        "last_check": last_check if isinstance(last_check, dict) else None,
    }

# the one place that edits the saved lsit
# the lock makes threads take turns and writes a draft file first so a crash cant leave a half written list
def change(edit, path=None):
    path = Path(path) if path else default_path()
    with LOCK:
        watchlist = load(path)
        edit(watchlist)
        path.parent.mkdir(parents=True, exist_ok=True)
        draft = path.with_suffix(".tmp")
        draft.write_text(json.dumps(watchlist, indent=2), encoding="utf-8")
        os.replace(draft, path)


def add(link, path=None, fetch=fetcher.fetch_videos):
    link = channel_link(link)
    if not link:
        raise WatchError("That is not a channel link. Use one like youtube.com/@name.")
    found = fetch(link, KNOWN_LIMIT)
    channel = {
        "id": found.get("channel_id") or link,
        "name": found.get("channel") or found["name"],
        "link": link,
        # notes the videos already on the cannel when you add it
        # without this adding a cheannel would download its old videos too
        "seen": [video["id"] for video in found["videos"]],
    }

    def edit(watchlist):
        if any(item["id"] == channel["id"] for item in watchlist["channels"]):
            raise WatchError(f"You already watch {channel['name']}.")
        watchlist["channels"].append(channel)

    change(edit, path)
    return channel


def remove(channel_id, path=None):
    def edit(watchlist):
        watchlist["channels"] = [item for item in watchlist["channels"] if item["id"] != channel_id]

    change(edit, path)


def mark_seen(channel_id, video_ids, path=None):
    def edit(watchlist):
        for item in watchlist["channels"]:
            if item["id"] == channel_id:
                item["seen"].extend(video_id for video_id in video_ids if video_id not in item["seen"])

    change(edit, path)


def check(folder, options, path=None, history_path=None, fetch=fetcher.fetch_videos, run=runner.run, on_channel=None, on_progress=None, stop_event=None, delay=1.0):
    stop_event = stop_event or threading.Event()
    # turns off the date filter
    # An old end date would block every new upload and each new video should get its own file
    options = {**options, "after": "", "before": "", "merge": False}
    total = 0
    errors = 0

    def report(channel, state, saved=0, waiting=0):
        if on_channel:
            on_channel({"id": channel["id"], "name": channel["name"], "state": state, "saved": saved, "waiting": waiting})

    for position, channel in enumerate(load(path)["channels"]):
        if position:
            stop_event.wait(delay)
        if stop_event.is_set():
            break
        report(channel, "checking")
        try:
            videos = fetch(channel["link"], CHECK_LIMIT)["videos"]
        except Exception:
            errors += 1
            report(channel, "error")
            continue
        new = [{**video, "channel": video.get("channel") or channel["name"]} for video in videos if video["id"] not in channel["seen"]]
        if not new:
            report(channel, "done")
            continue
        result = run(
            new,
            folder,
            on_progress=on_progress,
            stop_event=stop_event,
            delay=delay,
            options=options,
            name=channel["name"],
            downloaded=history.load(history_path),
            on_saved=lambda video_ids: history.add(video_ids, history_path),
        )
        # only saved or skipped videos are marked as seen
        # videos with no captions yet are left out
        # so they are tried again next time
        finished = [video["id"] for video in result["saved"] + result["skipped"] if video.get("live_status") != "is_upcoming"]
        mark_seen(channel["id"], finished, path)
        total += len(result["saved"])
        report(channel, "done", len(result["saved"]), len(result["no_captions"]) + len(result["failed"]))

    summary = {"time": datetime.now().strftime("%Y-%m-%d %H:%M"), "saved": total, "errors": errors}
    stopped = stop_event.is_set()
    if not stopped:
        change(lambda watchlist: watchlist.update(last_check=summary), path)
    return {**summary, "stopped": stopped}
