import re
from pathlib import Path

from tube2txt.core import formats

DEFAULT_TEMPLATE = "{title}"
PLACEHOLDER = re.compile(r"\{(title|channel|date|id)\}")

# because some titles have these chatacters in them however file naming forbids them
FORBIDDEN = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{n}" for n in range(1, 10)), *(f"LPT{n}" for n in range(1, 10))}


def safe_name(title):
    name = FORBIDDEN.sub("", title or "")
    name = re.sub(r"\s+", " ", name).strip(" .")
    name = name[:120].strip(" .")
    if not name or name.upper() in RESERVED:
        name = f"video {name}".strip()
    return name

# it splits on "/" befor efilling the blanks, so a slash inside a title cant create a folder
def fill(template, video, no_date="No date", no_channel="Unknown channel"):
    values = {
        "title": video.get("title") or "",
        "channel": video.get("channel") or no_channel,
        "date": formats.format_date(video.get("date")) or no_date,
        "id": video.get("id") or "",
    }
    pieces = [piece for piece in re.split(r"[\\/]", template or DEFAULT_TEMPLATE) if piece.strip()]
    pieces = pieces or [DEFAULT_TEMPLATE]
    return [safe_name(PLACEHOLDER.sub(lambda match: values[match[1]], piece)) for piece in pieces]


def merged_name(name):
    return safe_name(name or "Transcripts")


def preview(template, video, extension):
    parts = fill(template, video, no_date="YYYY-MM-DD", no_channel="Channel")
    return "/".join(parts) + f".{extension}"


# two videos can have the same title, the second file would overwrite the first, adding ID keeps both
def free_path(folder, parts, extension, video_id):
    *folders, name = parts
    directory = Path(folder).joinpath(*folders)
    path = directory / f"{name}.{extension}"
    if path.exists():
        path = directory / f"{name} [{video_id}].{extension}"
    return path
