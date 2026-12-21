import json
import threading

import webview

from tube2txt.core import fetcher, formats, history, naming, runner, settings


# the pause between videos, rapid requests through youtube api can get blocked
DELAY_SECONDS = 1.0


class Api:
    def __init__(self):
        self._thread = None
        self._stop = threading.Event()
        self._transcripts = ""

    def find_videos(self, link):
        link = (link or "").strip()
        if not link:
            return {"ok": False, "error": "Paste a link first."}
        if "://" not in link:
            link = "https://" + link
        
        # we dont want a video that is private or not found or causing errors to appear 
        try:
            result = fetcher.fetch_videos(link)
        except Exception:
            #  any failure here becomes one friendly {ok: False, error} message, so the page always gets something it can show.
            return {"ok": False, "error": "Could not read that link. Is it a YouTube video, playlist or channel?"}
        return {"ok": True, **result}

    def get_settings(self):
        return settings.load()

    # web page cant open a windows fodler window, so python does it,
    # the folder is saved right away so its still there next time you open the app
    def pick_folder(self):
        chosen = webview.windows[0].create_file_dialog(webview.FileDialog.FOLDER)
        if not chosen:
            return None
        folder = chosen[0]
        settings.save({**settings.load(), "folder": folder})
        return folder

    def save_options(self, options):
        settings.save({**settings.load(), **settings.clean_options(options)})

    def preview_name(self, options, video, name=None):
        options = settings.clean_options(options)
        extension = formats.EXTENSIONS[options["format"]]
        if options["merge"] and options["format"] in formats.MERGE_FORMATS:
            return f"{naming.merged_name(name)}.{extension}"
        return naming.preview(options["template"], video or {}, extension)

    def history_count(self):
        return len(history.load())

    def clear_history(self):
        history.clear()

    # the text can be huge so python keeps it until the page asks
    def get_transcripts(self):
        return self._transcripts

    def start_download(self, videos, folder, options=None, name=None):
        if not videos:
            return {"ok": False, "error": "Tick at least one video."}
        if not folder:
            return {"ok": False, "error": "Choose a folder first."}
        if self._thread and self._thread.is_alive():
            return {"ok": False, "error": "A download is already running."}
        # starts the download thread, the window stays usable while downloads are running and daemon=true lets it fully closee mid downloading
        self._stop.clear()
        self._transcripts = ""
        self._thread = threading.Thread(target=self._download, args=(videos, folder, settings.clean_options(options), name), daemon=True)
        self._thread.start()
        return {"ok": True}

    # raises a flage because the download loop has to stop itself safely between videos
    def stop_download(self):
        self._stop.set()

    def _download(self, videos, folder, options, name):
        try:
            result = runner.run(
                videos,
                folder,
                on_progress=lambda event: self._send("onProgress", event),
                stop_event=self._stop,
                delay=DELAY_SECONDS,
                options=options,
                name=name,
                downloaded=history.load(),
                on_saved=history.add,
            )
            self._transcripts = result.pop("combined", "")
            outcome = {"ok": True, **result}
        except OSError:
            outcome = {"ok": False, "error": "Could not write to that folder. Pick another one."}
        except Exception as error:
            outcome = {"ok": False, "error": f"The download stopped: {type(error).__name__}"}
        self._send("onDone", outcome)

    # this is hw python talks to the page 
    # json.dump stops quotes ina  title from breaking the javascript
    def _send(self, function, data):
        webview.windows[0].evaluate_js(f"{function}({json.dumps(data)})")
