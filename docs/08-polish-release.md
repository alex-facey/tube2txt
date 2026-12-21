# Step 8: Polish and release

## What it does
The app gets its finishing pixel touches. "One file" can be split into parts under a token limit. The History and Settings pages work, and the logo is now a T2T badge. The app is packed into `Tube2Txt.exe` and released on GitHub.

## New concepts
- **Auto-split:** videos are added to a part until one more would go over the limit, then a new part starts. A video is never cut in half, so a single huge video gets a part of its own.
- **CSS `round()`:** rounds the progress bar width down to whole 16px blocks.
- **Fake cursor:** VT323 is monospace, so the cursor sits at `letters x 1ch`. If the text is too long or selected, the normal cursor comes back.
- **`mix-blend-mode: difference`:** a white block on white turns black, and a black letter under it turns white.
- **PyInstaller:** packs Python, the libraries and `ui/` into one exe. While it runs, the files are unpacked into a temporary folder named by `sys._MEIPASS`.
- **`sys.frozen`:** is true inside the exe, so the daily task runs `Tube2Txt.exe --check` instead of Python.

## Files
| File | Change |
|---|---|
| `core/history.py` | Saves each video's title, channel and time, not just its ID. Old files of IDs still load |
| `core/formats.py` | `split` groups merged videos into parts |
| `core/runner.py` | Writes one file per part, numbered when there is more than one |
| `core/settings.py` | Remembers the token limit (default 150,000) |
| `app.py` | Finds `ui/` inside the exe, and runs the daily check with `--check` |
| `cli.py` | The daily task points at the exe when there is one |
| `ui/` | Block cursor, typing logo, block progress bar, Size row, press and hover effects |
| `requirements.txt` | Adds PyInstaller |
| `README.md` | Screenshot, build steps |
| `ui/icon.ico` | The T2T badge as the exe, window and taskbar icon. At 16px the letters are redrawn bolder so they stay readable |

## How to build the exe
```
pyinstaller --noconfirm --onefile --windowed --name Tube2Txt --icon ui\icon.ico --add-data "ui;ui" --paths . tube2txt\app.py
```
The exe is written to `dist\Tube2Txt.exe`.

## How to test
Run `python -m pytest`.

1. Click in the link box and type. A blinking block follows the text, and the letter under it turns white.
2. Select some text, or type past the end of the box. The normal cursor comes back.
3. Tick "One file". A Size row appears. Set it to 2000 and download a few videos. You get numbered parts.
4. Download some videos. The bar fills one block at a time and the logo lines keep typing until it ends.
5. Hover over an unticked box and press a small button. The box fills with dots and the button presses in.
6. Open `dist\Tube2Txt.exe`. It works like the Python version.
7. Open History. Your downloads are listed newest first, and "Clear history" empties it.. Open Settings and change the Size. The Size row on Download shows the same number. Turning "Check daily" on here ticks it on Watchlist too.. The exe, its taskbar button and the window show the T2T icon.. Turn on "Check daily" from the exe. In Task Scheduler, the task runs `Tube2Txt.exe --check`.
