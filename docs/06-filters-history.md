# Step 6: Filters and skip already-downloaded

## What it does
You can limit a download by upload date and length, and skip Shorts and livestreams. Videos you have downloaded before are skipped. "Clear history" forgets them without touching your files.

## New concepts
- **Filter:** a rule that gives a reason to skip a video, or nothing if the video is wanted.
- **Lookup:** the quick video list has no upload dates, so some filters ask about each video separately. This is slower.
- **History:** `history.json` in `%APPDATA%\\Tube2Txt` holds the IDs of downloaded videos. An ID never changes, a title can.
- **Cheap checks first:** anything already known is checked before asking YouTube.

## Files
| File | Change |
|---|---|
| `core/filters.py` | New. The skip rules, and when a lookup is needed |
| `core/history.py` | New. Loads, adds to and clears the history |
| `core/runner.py` | Skips unwanted videos and records saved ones |
| `core/fetcher.py` | Notes which videos are Shorts or livestreams |
| `core/settings.py` | Remembers the filters |
| `api.py` | History count and clear, passes history to the runner |
| `ui/` | "Only" and "Skip" rows, Skipped list |

## Limits
- A video is kept if YouTube does not say its date or length.
- In a playlist, a past livestream may not be marked as one.

## How to test
Run `python -m pytest`.

1. Find a channel, tick a few videos and download. The count of downloaded videos goes up.
2. Download the same ones again. Each is skipped as "already downloaded".
3. Press "Clear history" and download again. They save.
4. Set Max to 1 minute. Longer videos are skipped as "too long".
5. Set From to a recent date. Older videos are skipped as "too old".
6. Tick Shorts and Livestreams, then download some from those tabs. They are skipped.
7. Close and reopen the app. The filters are still set.
