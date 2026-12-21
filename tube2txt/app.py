import sys
from pathlib import Path

import webview

from tube2txt import cli
from tube2txt.api import Api

# inside the exe, the files are unpacked intoa  temporary folder, so the page has to be found there
UI_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "ui"


def main():
    # te exe has no python next to it os the daily task runs the exe itself with this flag
    if "--check" in sys.argv[1:]:
        sys.exit(cli.main())
    # uses the html index file 
    # js_api=Api() line is how th epage reaches python
    webview.create_window(
        "Tube2Txt",
        url=str(UI_DIR / "index.html"),
        js_api=Api(),
        width=1180,
        height=800,
        min_size=(720, 560),
    )
    # sts the window and taskbar icon
    webview.start(icon=str(UI_DIR / "icon.ico"))


if __name__ == "__main__":
    main()
