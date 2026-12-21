import json
import os
import re
from pathlib import Path

from tube2txt.core import formats, naming

DEFAULTS = {
    "folder": "", "format": "txt", "template": naming.DEFAULT_TEMPLATE, "header": False, "clean": False, "merge": False,
    "after": "", "before": "", "min_minutes": 0, "max_minutes": 0, "skip_shorts": False, "skip_live": False,
    "split_tokens": formats.SPLIT_TOKENS,
}

# Save settings in APPDATA because it is outside the project folder so they survive if app is updated or replaced
def default_path():
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / "Tube2Txt" / "settings.json"


# it reads saved settings and if file is missing or damaged it uses the defaults so it still opens instead of crashing
def load(path=None):
    path = Path(path) if path else default_path()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(DEFAULTS)
    if not isinstance(saved, dict):
        return dict(DEFAULTS)
    return {**DEFAULTS, **saved}

def clean_date(value):
    value = str(value or "")
    return value if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else ""


def clean_minutes(value):
    try:
        return max(int(value), 0)
    except (TypeError, ValueError):
        return 0


def clean_tokens(value):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return formats.SPLIT_TOKENS
    return value if value > 0 else formats.SPLIT_TOKENS


# a bad value falls back to the default instead of crashing
def clean_options(options):
    options = options or {}
    kind = options.get("format")
    template = str(options.get("template") or "").strip()
    return {
        "format": kind if kind in formats.EXTENSIONS else DEFAULTS["format"],
        "template": template or DEFAULTS["template"],
        "header": options.get("header") is True,
        "clean": options.get("clean") is True,
        "merge": options.get("merge") is True,
        "after": clean_date(options.get("after")),
        "before": clean_date(options.get("before")),
        "min_minutes": clean_minutes(options.get("min_minutes")),
        "max_minutes": clean_minutes(options.get("max_minutes")),
        "skip_shorts": options.get("skip_shorts") is True,
        "skip_live": options.get("skip_live") is True,
        "split_tokens": clean_tokens(options.get("split_tokens")),
    }


def save(settings, path=None):
    path = Path(path) if path else default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2), encoding="utf-8")
