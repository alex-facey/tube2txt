# Step 1: Skills, design and setup

## What it does

You paste a YouTube video, playlist or channel link into a native window and press **Find videos**. The app lists every video it found as a checklist, all ticked, and you can untick any you don't want. Nothing is downloaded yet. That is Step 2.

The look comes from the `inspo/` photos: black and white only, square pixel corners, Press Start 2P for titles and VT323 for text, and dither patterns instead of shadows or grey.

## New concepts

- **venv:** a private folder of packages for this project only. `requirements.txt` lists what goes in it.
- **pywebview:** opens a desktop window that shows `ui/index.html`. It is not a browser tab, so the app feels like a real program.
- **`js_api`:** a Python object given to the window. Its public methods become `window.pywebview.api.<method>()` in JavaScript. Each call returns a promise, and pywebview runs it on its own thread, so a slow lookup doesn't freeze the window.
- **yt-dlp flat extraction:** `extract_flat` lists a playlist or channel without opening each video, so it is fast. A channel comes back as nested tabs (Videos, Shorts, Live), so `flatten` opens them and `unique` removes repeats.
- **`<template>`:** a hidden chunk of HTML that JavaScript copies once per video to build each row.
- **`textContent` vs `innerHTML`:** titles come from the internet, so we put them in with `textContent`, which never runs them as HTML.

Docs: [pywebview](https://pywebview.flowrl.com/), [yt-dlp embedding](https://github.com/yt-dlp/yt-dlp#embedding-yt-dlp), [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) (used from Step 2).

## Files

| File | Job |
|---|---|
| `tube2txt/app.py` | Opens the window on `ui/index.html` and hands it the `Api` object |
| `tube2txt/api.py` | `find_videos(link)`: cleans the link, calls the fetcher, returns `{ok, ...}` or `{ok: False, error}` so the page never sees a crash |
| `tube2txt/core/fetcher.py` | Turns a link into `{kind, name, videos}` with yt-dlp. No UI code, so it is testable |
| `ui/index.html` | Sidebar, link box, results panel, and the row `<template>` |
| `ui/style.css` | The pixel look (the design from the mockup) |
| `ui/app.js` | Calls Python, builds the rows, keeps "Select all" and the "N of M ticked" count right |
| `requirements.txt`, `pytest.ini` | Packages, and a setting so tests can import `tube2txt` |

## How to test

Run the app: `.venv\Scripts\python -m tube2txt.app`

1. The window opens with the sidebar and an empty link box, and no results panel.
2. Click **Find videos** with the box empty: a `!` line says to paste a link.
3. Paste a single video link: "Video" panel, 1 video, ticked.
4. Paste a playlist link: "Playlist" panel with its title and all videos ticked.
5. Paste a channel like `youtube.com/@Computerphile` (no `https://`): "Channel" panel, a long list, all ticked.
6. Untick one row: its title gets a line through it and the count drops. Untick some, and "Select all" shows a dash.
7. Click "Select all" to untick everything, then again to tick everything.
8. Type nonsense and search: a friendly error appears, and the app stays open.

Run the automated tests: `.venv\Scripts\python -m pytest`
