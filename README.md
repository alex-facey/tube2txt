# Tube2Txt

## Why

I wanted a way to mass convert Youtube videos into transcripts, so I could turn whole playlists or channels into text files and give AI the context it needs when I'm building things or learning something new. Copying transcripts one video at a time got old fast, and the tools out there that already do this are full of ads, so I wanted my own clean version with no ads or paywalls. I also wanted to test out and use my Claude code subscription more than I had been, so this was a good small project to build with it.

![App screenshot](screenshots/app.png)

## Features

- Paste one link (video, playlist or whole channel) and get a transcript for every video
- Checklist of every video found, so you can untick the ones you don't want
- Pick the download folder, file type (txt, md, srt, vtt, json or AI-ready) and a file name template (the video title by default)
- AI-ready format: one clean markdown file with a heading per video, made for pasting into AI tools
- Token counter, plus a "Copy all" button that copies every transcript at once
- Clean mode removes timestamps, `[Music]` tags so it reads like normal text
- Merge mode puts a whole playlist into one file, split into numbered parts under a token limit you set
- Metadata header at the top of each file (title, channel, date, link, length)
- Filters by date range and video length, and can skip Shorts and livestreams
- Skips videos you've already downloaded, so running a channel again only grabs new uploads
- Watch a channel: new uploads are grabbed when you open the app, with an optional daily check
- Custom pixel-style design, with hover tips on the options that need explaining
- Completely free with no ads: no API keys, paywalls or paid services

## What I Learned
- How to build a desktop app with a Python backend and an HTML/CSS/JS frontend using pywebview, and how the page and Python talk through a bridge
- Running long jobs on a background thread so the window stays responsive, and sending live progress back to the UI
- Using yt-dlp to turn videos, playlists and channels into video lists, and handling YouTube rate limits and IP blocks
- Keeping core logic separate from the UI so it can be tested on its own with pytest
- Packaging a Python app into a single .exe with PyInstaller and publishing it as a GitHub release
- Working like a real team: one GitHub issue and branch per step, pull requests, and a project board to track progress

My rough notes from each step are in [learningLog.md](learningLog.md).

## How to Run/Use
Windows only.

1. Download the latest `.exe` from the Releases page
2. Open it, paste a YouTube link and pick a folder
3. Choose your options and press Download

## Run from source

1. `python -m venv .venv` then `.venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. `python -m tube2txt.app`

Run the tests with `python -m pytest`.

## Build the exe

```
pyinstaller --noconfirm --onefile --windowed --name Tube2Txt --icon ui\icon.ico --add-data "ui;ui" --paths . tube2txt\app.py
```

The exe is written to `dist\Tube2Txt.exe`.
