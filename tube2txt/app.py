from pathlib import Path

import webview

from tube2txt.api import Api

UI_DIR = Path(__file__).resolve().parent.parent / "ui"


def main():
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
    webview.start()


if __name__ == "__main__":
    main()
