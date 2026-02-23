from __future__ import annotations

import threading
import time
import webbrowser

from app.main import app


def open_browser() -> None:
    time.sleep(1.0)
    webbrowser.open("http://127.0.0.1:8050")


if __name__ == "__main__":
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=8050, debug=False)
