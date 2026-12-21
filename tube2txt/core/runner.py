import threading
from pathlib import Path

from tube2txt.core import cleaner, fetcher, filters, formats, naming, tokens, transcripts

# the extra lookup is slow so it only happens when the chosen options use it
def needs_details(kind, template, header):
    if kind == "ai" or (header and kind in formats.HEADER_FORMATS):
        return True
    return "{date}" in template or "{channel}" in template


# main loop that saves each ticked video
def run(videos, folder, get_transcript=transcripts.get_transcript, on_progress=None, stop_event=None, delay=0, options=None, get_details=fetcher.fetch_details, name=None, downloaded=(), on_saved=None):
    stop_event = stop_event or threading.Event()
    options = options or {}
    kind = options.get("format") or "txt"
    template = options.get("template") or naming.DEFAULT_TEMPLATE
    header = bool(options.get("header"))
    extension = formats.EXTENSIONS[kind]
    clean = bool(options.get("clean"))
    merge = bool(options.get("merge")) and kind in formats.MERGE_FORMATS
    # one combined file cant use a per video name template
    if merge: 
        template = naming.DEFAULT_TEMPLATE
    blocks = []

    # the runner calles whatever function its given so it needs no window and can be tested alone
    def report(video, status, reason=None, count=None):
        if on_progress:
            done = len(saved) + len(no_captions) + len(failed) + len(skipped)
            on_progress({"done": done, "total": len(videos), "title": video["title"], "status": status, "reason": reason, "tokens": count})

    def look_up(video):
        try:
            found = get_details(video["id"])
        except Exception:
            return video, False
        return {**video, **{key: value for key, value in found.items() if value}}, True

    def skip(video, reason):
        skipped.append({**video, "reason": reason})
        report(video, "skipped", reason)

    Path(folder).mkdir(parents=True, exist_ok=True)
    saved = []
    no_captions = []
    failed = []
    skipped = []
    requested = False
    for video in videos:
        if stop_event.is_set():
            break
        # skips a video early so a skipped video costs no waiting and no requests to youtube
        unwanted = "already downloaded" if video["id"] in downloaded else filters.reason(video, options)
        if unwanted:
            skip(video, unwanted)
            continue
        if requested:
            # pauses like a sleep but wakes at once if stop button pressed
            stop_event.wait(delay)
            if stop_event.is_set():
                break
        requested = True
        note = None
        # fetches the missing details and filters again, since the first check didnt have them 
        # it remmbers the lookup so the same video isnt fetched twice 
        looked_up = filters.needs_lookup(video, options)
        if looked_up:
            video, found = look_up(video)
            if not found:
                note = "filters not checked"
            unwanted = filters.reason(video, options)
            if unwanted:
                skip(video, unwanted)
                continue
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
        if not looked_up and needs_details(kind, template, header):
            # if the lookup fails, the transcript is still worth saving
            video, found = look_up(video)
            if not found:
                note = "no date or channel"
        if clean:
            snippets = cleaner.clean(snippets)
        block = formats.render(kind, snippets, video, header, clean, labelled=True)
        blocks.append(block)
        if merge:
            count = tokens.estimate(block)
            saved.append({**video, "tokens": count})
            report(video, "added", note, count)
            continue
        content = formats.render(kind, snippets, video, header, clean)
        path = naming.free_path(folder, naming.fill(template, video), extension, video["id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        count = tokens.estimate(content)
        saved.append({**video, "file": path.relative_to(folder).as_posix(), "tokens": count})
        if on_saved:
            on_saved([video["id"]])
        report(video, "saved", note, count)
    stopped = len(saved) + len(no_captions) + len(failed) + len(skipped) < len(videos)
    # its built even without merge mode so "Copy all" always works
    combined = formats.merge(kind, blocks, name) if blocks else ""
    merged = None
    if merge and blocks:
        merged = []
        first = 0
        parts = formats.split(kind, blocks, name, options.get("split_tokens") or formats.SPLIT_TOKENS)
        for number, part in enumerate(parts, start=1):
            text = formats.merge(kind, part, name)
            # numbers the files only when theres more then one part
            label = naming.merged_name(name) + (f" (part {number})" if len(parts) > 1 else "")
            path = naming.free_path(folder, [label], extension, saved[first]["id"])
            path.write_text(text, encoding="utf-8")
            merged.append({"file": path.name, "tokens": tokens.estimate(text)})
            first += len(part)
        # in merge mode: records the merged videos only after the combined file is written. If writing fails they arent wrongly marked as sdownlaoded   
        if on_saved:
            on_saved([video["id"] for video in saved])
    return {
        "saved": saved, "no_captions": no_captions, "failed": failed, "skipped": skipped, "stopped": stopped,
        "merged": merged, "combined": combined,
    }
