# Tube2Txt

## Why

I wanted a way to mass convert YouTube videos into transcripts, so I could turn whole playlists or channels into text files and give AI the context it needs when I'm building things or learning something new. Copying transcripts one video at a time got old fast, and the tools out there that already do this are full of ads, so I wanted my own clean version with no ads or paywalls. I also wanted to test out and use my Claude Code subscription more than I had been, so this was a good small project to build with it.

![App screenshot](screenshots/app.png)

## Features

- Paste one link (video, playlist or whole channel) and get a transcript for every video
- Checklist of every video found, so you can untick the ones you don't want
- Pick the download folder, file type (txt, md, srt, vtt, json or AI-ready) and a file name template (the video title by default)
- AI-ready format: one clean markdown file with a heading per video, made for pasting into AI tools
- Token counter, plus a "Copy all" button that copies every transcript at once
- Clean mode removes timestamps, `[Music]` tags and repeated lines so it reads like normal text
- Merge mode puts a whole playlist into one file
- Metadata header at the top of each file (title, channel, date, link, length)
- Filters by date range and video length, and can skip Shorts and livestreams
- Skips videos you've already downloaded, so running a channel again only grabs new uploads
- Watch a channel: new uploads are grabbed when you open the app, with an optional daily check
- Custom pixel-style design, with hover tips explaining every option
- Completely free with no ads: no API keys, paywalls or paid services

## What I Learned
*I'll update this section each time I work on it

## How to Run/Use
Windows only.

1. Download the latest `.exe` from the Releases page
2. Open it, paste a YouTube link and pick a folder
3. Choose your options and press Start
