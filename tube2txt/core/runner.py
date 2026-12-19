import threading
from pathlib import Path

from tube2txt.core import fetcher, formats, naming, tokens, transcripts

# the extra lookup is slow so it only happens when the chosen options use it
def needs_details(kind, template, header):
    if kind == "ai" or (header and kind in formats.HEADER_FORMATS):
        return True
    return "{date}" in template or "{channel}" in template


# main loop that saves each ticked video
def run(videos, folder, get_transcript=transcripts.get_transcript, on_progress=None, stop_event=None, delay=0, options=None, get_details=fetcher.fetch_details):
    stop_event = stop_event or threading.Event()
    options = options or {}
    kind = options.get("format") or "txt"
    template = options.get("template") or naming.DEFAULT_TEMPLATE
    header = bool(options.get("header"))
    extension = formats.EXTENSIONS[kind]

    # the runner calles whatever function its given so it needs no window and can be tested alone
    def report(video, status, reason=None, count=None):
        if on_progress:
            done = len(saved) + len(no_captions) + len(failed)
            on_progress({"done": done, "total": len(videos), "title": video["title"], "status": status, "reason": reason, "tokens": count})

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
        note = None
        if needs_details(kind, template, header):
            # if the lookup fails, the transcript is still worth saving
            try:
                found = get_details(video["id"])
                video = {**video, **{key: value for key, value in found.items() if value}}
            except Exception:
                note = "no date or channel"
        content = formats.render(kind, snippets, video, header)
        path = naming.free_path(folder, naming.fill(template, video), extension, video["id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        count = tokens.estimate(content)
        saved.append({**video, "file": path.relative_to(folder).as_posix(), "tokens": count})
        report(video, "saved", note, count)
    stopped = len(saved) + len(no_captions) + len(failed) < len(videos)
    return {"saved": saved, "no_captions": no_captions, "failed": failed, "stopped": stopped}
