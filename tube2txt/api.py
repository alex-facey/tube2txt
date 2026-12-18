from tube2txt.core import fetcher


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
