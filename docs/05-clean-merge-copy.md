# Step 5: Clean mode, merge mode and copy

## What it does
Clean mode tidies the text. "One file" puts a whole download into a single file. "Copy all" copies every transcript from the last download so you can paste it somewhere else.

## Concepts
- **Clean mode:** drops bracketed tags like `[Music]` and music notes. Repeated lines stay. `srt` and `vtt` keep their times. `json` loses them.
- **Merge mode:** one file named after the playlist or channel, for `txt`, `md`, AI ready and `json`. The name template is not used.
- **Total tokens:** the same estimate, run on the whole merged text. It shows in the log.
- **Clipboard:** where copied text goes. The page asks Python for the text, then writes it with `navigator.clipboard`.

The merged file is written when the run finishes or you press Stop. Closing the app part way writes nothing.

Docs: [Clipboard writeText](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/writeText), [pywebview API](https://pywebview.flowrl.com/api/)

## Files
| File | What changed |
|---|---|
| `core/cleaner.py` | New. Clean mode |
| `core/formats.py` | Labels each video in a block and joins blocks |
| `core/runner.py` | Cleans, merges and collects the text to copy |
| `core/naming.py` | Name of the merged file |
| `core/settings.py` | Remembers Clean and One file |
| `api.py` | `get_transcripts`, and the playlist name is passed through |
| `ui/` | Two new ticks and the Copy all button |

## How to test
Run `.venv\Scripts\python -m tube2txt.app`.
1. Find a playlist, pick `txt`, tick "One file". The name box greys out and the preview shows the playlist name.
2. Download. One file appears, with each video's title above its text. The log ends with the total tokens.
3. Press "Copy all" and paste into Notepad. You get every transcript.
4. Tick "Clean" and download a video with music in it. No `[Music]` tags.
5. Pick `srt`. "One file" greys out.
6. Untick "One file" and download. Separate files again, and "Copy all" still copies everything.
7. Close and reopen. The ticks are remembered.

Tests: `.venv\Scripts\python -m pytest`
