# Step 4: Output options

## What it does
You pick the file type and how files are named. You can add the video's details to the top of each file, and the log shows roughly how many tokens each file is.

## Concepts
- **File formats:** the same captions written different ways. `txt` and `md` are for reading, `srt` and `vtt` are subtitle files with a start and end time on each line, `json` is data for other programs.
- **AI ready:** a Markdown file with the title, channel, date and link, then the text as flowing lines.
- **Name template:** text with blanks (`{title}`, `{channel}`, `{date}`, `{id}`) filled in for each video. A `/` makes a folder.
- **Metadata:** details about the video rather than what is said in it.
- **Tokens:** the chunks AI models read text in. One is about 4 characters of English, so the count is an estimate.
- **Extra lookup:** the list of videos has no upload dates, so the app asks YouTube about one video when a date, channel or header needs it.

Docs: [yt-dlp](https://github.com/yt-dlp/yt-dlp#embedding-yt-dlp), [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api), [WebVTT](https://developer.mozilla.org/en-US/docs/Web/API/WebVTT_API)

## Files
| File | What changed |
|---|---|
| `core/formats.py` | New. Turns captions into each file type |
| `core/naming.py` | New. Fills the name template and makes safe file names |
| `core/tokens.py` | New. Estimates tokens |
| `core/runner.py` | Uses the chosen options; naming moved out |
| `core/fetcher.py` | `fetch_details` looks up one video |
| `core/settings.py` | Remembers the options and replaces bad values |
| `core/transcripts.py` | Plain text writing moved to `formats.py` |
| `api.py` | `save_options`, `preview_name`, options passed to the download |
| `ui/` | The options strip, tooltips and live preview |

## How to test
Run `.venv\Scripts\python -m tube2txt.app`.
1. Find a playlist. Type a template like `{channel}/{title}`. The preview changes as you type.
2. Hover each `i`. A tooltip appears.
3. Pick `srt` or `AI ready`. "Details at top" greys out.
4. Pick `AI ready`, use `{date} - {title}`, and download two videos. The files are `.md`, have real dates, and the log shows tokens.
5. Pick `txt`, tick "Details at top" and download. The details are at the top of the file.
6. Close and reopen the app. Your type, template and tick are remembered.

Tests: `.venv\Scripts\python -m pytest`
