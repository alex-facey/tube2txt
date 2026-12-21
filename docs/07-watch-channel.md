# Step 7: Watch a channel

## What it does
You add channels to a watchlist. Each time the app opens, it saves the transcripts of videos uploaded since you added them. "Check daily" makes Windows do the same check once a day, even when the app is closed.

## New concepts
- **Watchlist:** `watchlist.json` in `%APPDATA%\Tube2Txt` holds each channel and the video IDs already dealt with. Anything not in that list is new.
- **CLI:** a program with no window. `cli.py` does one check and closes.
- **Windows Task Scheduler:** the part of Windows that starts programs at set times. The toggle adds or removes one task.
- **Exit code:** the number a program returns when it ends. 0 means it worked.
- **Lock:** makes two threads take turns changing the same file.

## Files
| File | Change |
|---|---|
| `core/watcher.py` | New. The watchlist, and checking channels for new uploads |
| `cli.py` | New. The daily check, and turning the Windows task on or off |
| `core/fetcher.py` | Can fetch only the newest videos, and returns the channel ID |
| `api.py` | Watchlist functions. A check and a download never run at the same time |
| `ui/` | The Watchlist page and working sidebar links |

## Good to know
- The daily check is hidden: it runs pythonw (or the exe with --check), so no app window or terminal window opens.
- A video with no captions yet is tried again at the next check.
- Watched channels use the options from the Download page, except the dates and "One file".
- Each check looks at the newest 50 videos in each channel tab. If a channel posts more than that between checks, the oldest are missed.
- The daily task stores the project's location. If you move the project folder, turn the toggle off and on again.

## How to test
Run `python -m pytest`.

1. Open Watchlist and add a channel. It appears in the list, and nothing downloads.
2. Add the same channel again, then paste a video link. Each shows a message.
3. Press "Check now". The channel shows "checking", then "up to date".
4. To fake a new upload, close the app, open `%APPDATA%\Tube2Txt\watchlist.json`, delete the first ID in `seen` (and its comma), and save. Open the app. That video is saved, unless you have downloaded it before.
5. Tick "Check daily". Open Task Scheduler and find "Tube2Txt daily check". Right-click it and choose Run. No window opens, and "Last Run Result" shows 0x0.
6. Untick it. The task is gone after a refresh.
7. Remove the channel. It leaves the list.
