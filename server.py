"""
server.py — Server web lokal ringan (Python stdlib) untuk menjalankan
Aplikasi BST Traversal Pariwisata Indonesia di browser.

Penggunaan:
    python server.py
    python server.py --port 8080 --no-browser
"""

from __future__ import annotations

import argparse
import functools
import http.server
import webbrowser
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent / "web"


class QuietUTF8Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".svg": "image/svg+xml",
        ".json": "application/json; charset=utf-8",
        ".csv": "text/csv; charset=utf-8",
    }

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> None:
    parser = argparse.ArgumentParser(description="Jalankan aplikasi web BST Pariwisata Indonesia.")
    parser.add_argument("--host", default="127.0.0.1", help="Host bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Port HTTP (default: 8080)")
    parser.add_argument("--no-browser", action="store_true", help="Jangan buka browser otomatis")
    args = parser.parse_args()

    handler = functools.partial(QuietUTF8Handler, directory=str(WEB_DIR))
    server = http.server.ThreadingHTTPServer((args.host, args.port), handler)
    url = f"http://{args.host}:{args.port}/"

    print(f"Server aktif di {url} (direktori: {WEB_DIR})")
    print("Tekan Ctrl+C untuk menghentikan server.")

    if not args.no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
