# remembers what youve already downloaded
# saves IDs because titles can change and/or repeat but the ID will be the same
import json
from datetime import datetime
from pathlib import Path

from tube2txt.core import settings


def default_path():
    return settings.default_path().with_name("history.json")

# turns an old plain ID or a new video into the same shape so old history files still load
def to_entry(item, saved=""):
    if isinstance(item, str):
        item = {"id": item}
    if not isinstance(item, dict) or not isinstance(item.get("id"), str):
        return None
    return {
        "id": item["id"],
        "title": str(item.get("title") or item["id"]),
        "channel": str(item.get("channel") or ""),
        "saved": str(item.get("saved") or saved),
    }


def entries(path=None):
    path = Path(path) if path else default_path()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(saved, list):
        return []
    found = {}
    for item in saved:
        entry = to_entry(item)
        # keeps only the first entry for each ID so a vdieo is never listed twice
        if entry and entry["id"] not in found:
            found[entry["id"]] = entry
    return list(found.values())


def load(path=None):
    return {entry["id"] for entry in entries(path)}

# saves the til, channel and time witht the ID, because an ID alone cant be shown on the history page
def add(videos, path=None):
    path = Path(path) if path else default_path()
    known = entries(path)
    seen = {entry["id"] for entry in known}
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    for item in videos:
        entry = to_entry(item, now)
        if entry and entry["id"] not in seen:
            seen.add(entry["id"])
            known.append(entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(known, indent=2, ensure_ascii=False), encoding="utf-8")


def clear(path=None):
    path = Path(path) if path else default_path()
    path.unlink(missing_ok=True)
