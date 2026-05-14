import webview
import threading
import time
import sys
from app import app

def start_flask():
    try:
        app.run(port=5000, debug=False, use_reloader=False)
    except Exception as e:
        print(f"Flask崩溃: {e}", file=sys.stderr)

if __name__ == "__main__":
    t = threading.Thread(target=start_flask, daemon=True)
    t.start()
    time.sleep(3)

    webview.create_window("树虫", "http://127.0.0.1:5000", width=1100, height=750)
    webview.start()