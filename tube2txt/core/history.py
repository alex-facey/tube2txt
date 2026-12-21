# remembers what youve already downloaded
# saves IDs because titles can change and/or repeat but the ID will be the same
import json
from pathlib import Path

from tube2txt.core import settings


def default_path():
    return settings.default_path().with_name("history.json")


def load(path=None):
    path = Path(path) if path else default_path()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    if not isinstance(saved, list):
        return set()
    return {item for item in saved if isinstance(item, str)}


def add(video_ids, path=None):
    path = Path(path) if path else default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(load(path) | set(video_ids))), encoding="utf-8")


def clear(path=None):
    path = Path(path) if path else default_path()
    path.unlink(missing_ok=True)
