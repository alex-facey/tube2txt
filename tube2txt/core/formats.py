# all file writing styles live here in one place with no window cose so they can be tested alond
import html
import json

EXTENSIONS = {"txt": "txt", "md": "md", "ai": "md", "srt": "srt", "vtt": "vtt", "json": "json"}
HEADER_FORMATS = {"txt", "md", "vtt", "json"}


def to_text(snippets):
    lines = [snippet["text"].replace("\n", " ").strip() for snippet in snippets]
    return "\n".join(line for line in lines if line)


def format_date(upload_date):
    if not upload_date or len(upload_date) != 8:
        return ""
    return f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}"


def format_length(seconds):
    if not seconds:
        return ""
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02}:{seconds:02}" if hours else f"{minutes}:{seconds:02}"


def details(video):
    pairs = [
        ("Title", video.get("title")),
        ("Channel", video.get("channel")),
        ("Date", format_date(video.get("date"))),
        ("Link", video.get("url")),
        ("Length", format_length(video.get("duration"))),
    ]
    return [(label, value) for label, value in pairs if value]


def timestamp(seconds, separator):
    total = round(seconds * 1000)
    hours, total = divmod(total, 3_600_000)
    minutes, total = divmod(total, 60_000)
    seconds, milliseconds = divmod(total, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02}{separator}{milliseconds:03}"

# youtubes captions overlap so each line ends when the next one starts
def cues(snippets):
    spoken = [snippet for snippet in snippets if snippet["text"].strip()]
    for index, snippet in enumerate(spoken):
        end = snippet["start"] + snippet["duration"]
        if index + 1 < len(spoken):
            end = min(end, spoken[index + 1]["start"])
        yield snippet["start"], end, snippet["text"].strip()


def to_srt(snippets):
    blocks = [
        f"{number}\n{timestamp(start, ',')} --> {timestamp(end, ',')}\n{text}\n"
        for number, (start, end, text) in enumerate(cues(snippets), start=1)
    ]
    return "\n".join(blocks)


def to_vtt(snippets, video, header):
    blocks = ["WEBVTT\n"]
    if header:
        blocks.append("NOTE\n" + "".join(f"{label}: {value}\n" for label, value in details(video)))
    blocks += [
        f"{timestamp(start, '.')} --> {timestamp(end, '.')}\n{html.escape(text, quote=False)}\n"
        for start, end, text in cues(snippets)
    ]
    return "\n".join(blocks)


def to_markdown(snippets, video, header):
    parts = [f"# {video['title']}"]
    if header:
        parts.append("\n".join(f"- {label}: {value}" for label, value in details(video) if label != "Title"))
    parts.append(to_text(snippets))
    return "\n\n".join(part for part in parts if part)


def to_ai(snippets, video):
    facts = "\n".join(f"{label}: {value}" for label, value in details(video) if label != "Title")
    text = " ".join(to_text(snippets).split())
    return "\n\n".join(part for part in [f"# {video['title']}", facts, "## Transcript", text] if part)


def to_json(snippets, video, header):
    data = {label.lower(): value for label, value in details(video)} if header else {}
    data["segments"] = snippets
    return json.dumps(data, indent=2, ensure_ascii=False)


def render(kind, snippets, video, header=False):
    if kind == "srt":
        return to_srt(snippets)
    if kind == "vtt":
        return to_vtt(snippets, video, header)
    if kind == "md":
        return to_markdown(snippets, video, header)
    if kind == "ai":
        return to_ai(snippets, video)
    if kind == "json":
        return to_json(snippets, video, header)
    text = to_text(snippets)
    if header:
        facts = "\n".join(f"{label}: {value}" for label, value in details(video))
        return f"{facts}\n\n{text}"
    return text
