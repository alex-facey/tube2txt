# Step 3: Background work

## What it does

Downloads now run in the background, so the window stays responsive. A block progress bar and a terminal-style log update after every video. A Stop button ends the download after the current video, and the app pauses 1 second between videos so YouTube is less likely to block you.

## New concepts

- **Thread:** a second line of work running alongside the first. `start_download` starts one and returns straight away.
- **Daemon thread:** a thread that doesn't keep the app alive, so closing the window ends it.
- **Pushing updates:** Python runs a JavaScript function in the page with `window.evaluate_js(...)`. `json.dumps` turns the data into something safe to put inside that call.
- **Callback:** `runner.run` takes an `on_progress` function and calls it after each video. The runner doesn't know about the window, so it can still be tested alone.
- **Event:** an on/off flag shared between threads. Stop switches it on and the loop checks it between videos.
- **Interruptible delay:** `stop_event.wait(1.0)` pauses for 1 second but wakes at once if Stop is pressed.

Docs: [pywebview evaluate_js](https://pywebview.flowrl.com/api/#window-evaluate-js), [Python threading](https://docs.python.org/3/library/threading.html).

## Files

| File | Change |
|---|---|
| `tube2txt/core/runner.py` | Reports progress, waits between videos, stops when the flag is on |
| `tube2txt/api.py` | Runs the runner on a thread, pushes `onProgress` and `onDone` to the page, adds `stop_download` |
| `ui/index.html`, `ui/style.css` | Progress bar, log and Stop button |
| `ui/app.js` | `onProgress` and `onDone` update the page, Stop button, buttons disabled while running |

## How to test

Run the app: `.venv\Scripts\python -m tube2txt.app`

1. Find a playlist with 10 or more videos, choose a folder and press **Download**.
2. The bar fills and the count goes up one video at a time, about a second or more apart.
3. The log gets one line per video.
4. While it runs, you can still scroll the list and move the window. **Find videos** and **Choose** are disabled.
5. Press **Stop**: it says "Stopping...", then the result starts with "Stopped." and no more files appear.
6. Press **Download** again: it starts from the beginning. Files that already exist are saved again with the video ID in the name (skipping them comes in Step 6).
7. Close the window during a download: the app closes.

Run the automated tests: `.venv\Scripts\python -m pytest`
