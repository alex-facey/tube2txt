import re
import threading
from pathlib import Path

from tube2txt.core import transcripts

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


# two videos can have the same title, the second file would overwrite the first, adding ID keeps both
def free_path(folder, title, video_id):
    path = Path(folder) / f"{safe_name(title)}.txt"
    if path.exists():
        path = Path(folder) / f"{safe_name(title)} [{video_id}].txt"
    return path

# main loop that saves each ticked video
def run(videos, folder, get_transcript=transcripts.get_transcript, on_progress=None, stop_event=None, delay=0):
    stop_event = stop_event or threading.Event()

    # the runner calles whatever function its given so it needs no window and can be tested alone
    def report(video, status, reason=None):
        if on_progress:
            done = len(saved) + len(no_captions) + len(failed)
            on_progress({"done": done, "total": len(videos), "title": video["title"], "status": status, "reason": reason})

    Path(folder).mkdir(parents=True, exist_ok=True)
    saved = []
    no_captions = []
    failed = []
    for index, video in enumerate(videos):
        if index:
            # pauses like a sleep but wakes at once if stop button pressed
            stop_event.wait(delay)
        if stop_event.is_set():
            break
        try:
            snippets = get_transcript(video["id"])
        except transcripts.NoCaptions:
            no_captions.append(video)
            report(video, "no_captions")
            continue
        # its recorded tot ell user at end
        # we want to kepe going though the rest of list 
        except Exception as error:
            failed.append({**video, "reason": type(error).__name__})
            report(video, "failed", type(error).__name__)
            continue
        text = transcripts.to_text(snippets)
        path = free_path(folder, video["title"], video["id"])
        path.write_text(text, encoding="utf-8")
        saved.append({**video, "file": path.name})
        report(video, "saved")
    stopped = len(saved) + len(no_captions) + len(failed) < len(videos)
    return {"saved": saved, "no_captions": no_captions, "failed": failed, "stopped": stopped}
