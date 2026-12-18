# Step 2: Save transcripts

## What it does

After Step 1 finds the videos, you pick a folder and press **Download**. The app gets the captions of every ticked video and saves each one as a `.txt` file named after the video. The folder you pick is remembered for next time. Videos with no captions are skipped and listed at the end under "No captions". Videos that fail for another reason (for example a network error) are listed under "Failed".

## New concepts

- **youtube-transcript-api:** `YouTubeTranscriptApi().fetch(video_id)` returns the captions as snippets with `text`, `start` and `duration`. It raises an error when a video has no captions. We ask for English only for now.
- **Own error type:** `NoCaptions` lets the runner tell "this video has no captions" apart from "something broke", without knowing the library's errors.
- **Settings file:** a small JSON file in `%APPDATA%\Tube2Txt`. It lives outside the project, so it survives updates and never ends up in git. If it is missing or broken we fall back to defaults.
- **Folder picker:** the page can't open a native dialog, so it calls `pick_folder()` in `api.py`, and pywebview opens the real Windows folder dialog.
- **Safe file names:** Windows forbids `\ / : * ? " < > |` and names like `CON`. `safe_name` removes them. If two videos have the same title, the second gets its video ID added so nothing is overwritten.
- **Passing a function in:** `runner.run(...)` takes `get_transcript` as an argument, so tests can hand it a fake and never touch the internet.
- **Blocking for now:** the download runs in one call, so the button says "Working..." until it finishes. Step 3 moves it onto a thread with live progress.

Docs: [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api), [pywebview file dialogs](https://pywebview.flowrl.com/api/#webview-create-file-dialog).

## Files

| File | Job |
|---|---|
| `tube2txt/core/transcripts.py` | Gets the captions for one video and turns them into plain text |
| `tube2txt/core/settings.py` | Loads and saves the settings JSON |
| `tube2txt/core/runner.py` | Goes through the ticked videos and saves each as .txt, sorting them into saved, no captions and failed |
| `tube2txt/api.py` | New: `get_settings`, `pick_folder`, `start_download` |
| `ui/index.html`, `ui/style.css` | The footer (folder and Download button) and the result list |
| `ui/app.js` | Loads the saved folder, opens the picker, sends the ticked videos, shows the result |

## How to test

Run the app: `.venv\Scripts\python -m tube2txt.app`

1. Find a short channel or playlist. The footer shows "No folder chosen".
2. Click **Download** with no folder: a `!` line says to choose a folder.
3. Click **Choose**, pick or create an empty folder: its path shows in the footer.
4. Untick a video, then press **Download**: the button says "Working...", then the result line shows Saved / No captions / Failed.
5. Open the folder: one `.txt` per saved video, named after its title, with the transcript inside. The unticked video has no file.
6. Videos without captions appear under "No captions" and have no file.
7. Close the app and open it again: the folder is still filled in.
8. Untick everything and press Download: it asks you to tick at least one video.

Run the automated tests: `.venv\Scripts\python -m pytest`
