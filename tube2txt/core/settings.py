import json
import os
from pathlib import Path

DEFAULTS = {"folder": ""}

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


def save(settings, path=None):
    path = Path(path) if path else default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2), encoding="utf-8")
