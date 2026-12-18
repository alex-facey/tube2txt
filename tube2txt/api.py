import webview

from tube2txt.core import fetcher, runner, settings


class Api:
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

    def start_download(self, videos, folder):
        if not videos:
            return {"ok": False, "error": "Tick at least one video."}
        if not folder:
            return {"ok": False, "error": "Choose a folder first."}
        try:
            result = runner.run(videos, folder)
        except OSError:
            return {"ok": False, "error": "Could not write to that folder. Pick another one."}
        return {"ok": True, **result}
