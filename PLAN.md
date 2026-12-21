## MVP

Paste a YouTube link (a video, playlist or whole channel) and the app downloads the transcript of every video into a folder I choose. I pick the file type (txt, md, srt, vtt, json) and a name template like `{channel}/{date} - {title}`. Options: clean mode (no timestamps, `[Music]` tags or repeated lines), a metadata header at the top of each file (title, channel, date, link, length), and merge mode (a whole playlist in one file). Before downloading I can filter by date range, min/max length, and skip Shorts and livestreams. Videos I've already downloaded are skipped, so running a channel again only grabs new uploads. I can watch a channel so new videos are downloaded automatically. Everything is free: no API keys, no paid services.

## Stack

- Python + pywebview (a native desktop window that shows an HTML/CSS/JS page, so the UI can look like a real designed web app)
- HTML, CSS and plain JavaScript for the UI (no framework)
- yt-dlp (turns a link into a list of videos; channels come back as Videos/Shorts/Live tabs)
- youtube-transcript-api (gets the captions)
- pytest (tests for the core logic)
- PyInstaller (turns it into a .exe)
- Design skills for Claude Code: Anthropic's `frontend-design` and `aesthetic-frontend-skills`

## Look

Layout: a sidebar with pages (Download, Watchlist, History, Settings). Only the non-obvious options (e.g. AI-ready format, clean mode, merge mode, name templates) have a small info icon with a hover tooltip saying what it does. Obvious options get no tooltip.

It should look cool and custom, not like a default app with new colours. Starting idea: black, white and grey, square corners, pixel fonts (Press Start 2P for titles and buttons, VT323 for body text and the log; both free under the OFL licence, so the licence files go in the repo). The real look comes from my inspiration photos in step 1, and every step builds its parts of the page to match that design. Ideas: a pixel art logo, a block-style progress bar, a terminal-style log, buttons that invert on hover, a blinking cursor in the link box.

## Steps

8 steps, all features included. Steps can have substeps, listed as a checklist under the step.

- [x] Step 1: Skills, design and setup
  - AI installs the design skills into this project by running these itself (then I start a new session if they don't show up in the skills list):
    - `npx -y skills add anthropics/skills --skill frontend-design --agent claude-code`
    - `npx -y skills add alexiseverage/aesthetic-frontend-skills --agent claude-code`
  - I put inspiration screenshots in an `inspo/` folder. AI uses the skills to name the aesthetic, describe the vibe back to me and build a mockup of the main screen as an HTML page I can open in my browser.
  - Once I like it: venv, requirements.txt, folder structure, and the mockup becomes the real pywebview window, where I paste a video, playlist or channel link and see every video found as a checklist (all ticked by default, I can untick any I don't want).
  - [x] Install design skills
  - [x] Describe the aesthetic from inspo/
  - [x] HTML mockup of the main screen
  - [x] venv, requirements.txt, folders
  - [x] `app.py` opens the pywebview window
  - [x] `fetcher.py` and `api.py` find videos
  - [x] Checklist of videos in the page, all ticked
  - [x] Tests, doc, quiz
- [x] Step 2: Save transcripts (get the transcript of every ticked video and save each as .txt in a folder I pick; the app remembers my settings; videos with no captions are skipped and shown in a "no captions" list at the end)
  - [x] `transcripts.py` gets captions for one video
  - [x] `settings.py` saves and loads settings
  - [x] `runner.py` saves each ticked video as .txt
  - [x] Folder picker in the page
  - [x] "No captions" list at the end
  - [x] Tests, doc, quiz
- [x] Step 3: Background work (downloads run on a separate thread so the window doesn't freeze, Python sends live updates to the page for the progress bar and log, Stop button, small delay between videos so YouTube doesn't block me)
  - [x] Run downloads on a separate thread
  - [x] Live progress and log pushed to the page
  - [x] Stop button
  - [x] Delay between videos
  - [x] Tests, doc, quiz
- [x] Step 4: Output options (file types txt, md, srt, vtt, json, plus an "AI-ready" markdown format: a heading per video with title, channel, date and link, then the clean text, with a hover tooltip on it explaining what it adds and why it helps AI; name templates with a live preview, default is just the video title `{title}`; metadata header; a token counter showing roughly how many tokens each file is)
  - [x] `formats.py` for txt, md, srt, vtt, json
  - [x] AI-ready markdown format with tooltip
  - [x] `naming.py` templates with live preview
  - [x] Metadata header option
  - [x] `tokens.py` token counter per file
  - [x] Tests, doc, quiz
- [x] Step 5: Clean mode, merge mode and copy (merge is txt, md, AI-ready and json only; the token counter shows the total for the merged file; a "Copy all" button copies every transcript from the last download as one block, merged or not, ready to paste into Claude)
  - [x] `cleaner.py` clean mode
  - [x] Merge mode (txt, md, AI-ready, json)
  - [x] Total token count for the merged file
  - [x] "Copy all" button
  - [x] Tests, doc, quiz
- [x] Step 6: Filters and skip already-downloaded (date range, min/max length, skip Shorts and livestreams; a saved list of video IDs plus a button to clear it)
  - [x] `filters.py` date range and min/max length
  - [x] Skip Shorts and livestreams
  - [x] `history.py` saves video IDs and skips them
  - [x] Clear history button
  - [x] Tests, doc, quiz
- [x] Step 7: Watch a channel (a watchlist of channels; new uploads are checked and downloaded every time I open the app, plus an optional "check daily" toggle that the app sets up in Windows Task Scheduler for me, which runs a short hidden check once a day (no app window and no terminal window) and then closes, so nothing stays running in the background)
  - [x] `watcher.py` and the Watchlist page
  - [x] Check for new uploads when the app opens
  - [x] `cli.py` daily check
  - [x] "Check daily" toggle sets up Windows Task Scheduler
  - [x] Tests, doc, quiz
- [x] Step 8: Polish and release (custom pixel touches: block-style progress bar, hover and click effects, blinking cursor, pixel logo, small animations; then .exe with PyInstaller, README screenshot or GIF, GitHub release)
  - [x] Block progress bar, hover and click effects
  - [x] Blinking cursor, pixel logo, small animations
  - [x] Auto-split in merge mode: split the merged file into numbered parts under a token limit I can set (default 150k), only between videos
  - [x] PyInstaller .exe
  - [x] README screenshot or GIF
  - [x] History and Settings pages
  - [x] New logo and app icon
  - [ ] GitHub release

## File split

Each file has one job, like anki-city. When a step finishes, I comment the files that step created or changed (listed in the last column).

```
tube2txt/
  tube2txt/
    app.py
    api.py
    cli.py
    core/
      fetcher.py
      transcripts.py
      runner.py
      settings.py
      formats.py
      tokens.py
      naming.py
      cleaner.py
      filters.py
      history.py
      watcher.py
  ui/
    index.html
    style.css
    app.js
    fonts/
  tests/
  inspo/
  docs/
  .claude/skills/
  CLAUDE.md, PLAN.md, learningLog.md, README.md, requirements.txt
```

| File | Its one job | Step |
|---|---|---|
| `app.py` | Starts the app and opens the window | 1 |
| `api.py` | The bridge: Python functions the page can call (find videos, pick folder, start, stop) | 1, then grows each step |
| `core/fetcher.py` | Turns a link (video, playlist, channel) into a list of videos using yt-dlp | 1 |
| `ui/index.html` | The layout: sidebar and pages | 1 |
| `ui/style.css` | The look | 1, then grows each step |
| `ui/app.js` | Makes the page work: buttons, the checklist, calling Python, showing results | 1, then grows each step |
| `core/transcripts.py` | Gets the captions for one video | 2 |
| `core/runner.py` | Runs a whole download: goes through each ticked video and saves it | 2, then 3 |
| `core/settings.py` | Saves and loads my settings (folder, options) | 2 |
| `core/formats.py` | Writes the file: txt, md, srt, vtt, json, AI-ready, metadata header, merge | 4, then 5 |
| `core/tokens.py` | Estimates how many tokens a transcript is | 4 |
| `core/naming.py` | Turns a name template like `{title}` into a safe file name | 4 |
| `core/cleaner.py` | Clean mode: removes timestamps and tags | 5 |
| `core/filters.py` | Date, length, Shorts and livestream filters | 6 |
| `core/history.py` | Remembers which videos I already downloaded | 6 |
| `core/watcher.py` | The watchlist and checking channels for new uploads | 7 |
| `cli.py` | The daily check that Task Scheduler runs | 7 |
| `tests/` | One test file per core file (e.g. `test_cleaner.py`) | each step |

The `core/` files are plain Python and never touch the UI. The page only talks to them through `api.py`.

## How I'm using AI

- Build the project plan and CLAUDE.md
- Explain each new concept before the code
- Write the code (without comments)
- Review the comments I add
- Write a doc and quiz for each step, plus tests for the core logic

For every step:
1. AI explains the new concepts in simple English.
2. AI writes the code in small pieces, with no comments.
3. I go through the code and add comments in my own words, asking about anything I don't understand. AI checks my comments.
4. I run the manual test checklist and the pytest tests.
5. I explain the step back in my own words and do the quiz. I have to pass this (all questions right, retrying any I miss with a new question) before the step can be finished.
6. I write my rough notes in `learningLog.md`.
7. I do the git add, commit and push myself. AI tells me when to commit and gives an example commit message.
8. AI opens the PR and merges it, only after my OK each time. No AI attribution anywhere.

The goal is that I can explain every file in this project without notes, even though I didn't type all of it.

## Ideas after the MVP

- Whisper (runs on my computer, free) for videos with no captions
- Search across all saved transcripts, with a link that opens YouTube at that moment
- Caption language choice and auto-translate
- History tab with a re-download button
- Optional summaries with my own template (would cost API usage)
- Export to Notion or Obsidian
