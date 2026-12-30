"""Serve the AI Socket static files on this computer only, under the project subpath."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/ai-socket/"
# The main menu lists four reading pages; verification notes and the ranking exercise live in the footer.
NAV_PAGES = ("index.html", "questions.html", "framework.html", "essays.html")
SITE_PAGES = NAV_PAGES + ("lab.html", "spec.html", "spec-v02.html", "spec-v03.html")
PAGES = SITE_PAGES + tuple("zh-tw/" + name for name in SITE_PAGES)
FILES = {
    **{page: "text/html; charset=utf-8" for page in PAGES},
    "assets/mark.svg": "image/svg+xml",
    "assets/hero.webp": "image/webp",
    "assets/site.css": "text/css; charset=utf-8",
    "assets/cases.js": "text/javascript; charset=utf-8",
    "assets/lab.js": "text/javascript; charset=utf-8",
}


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        self.serve(send_body=True)

    def do_HEAD(self):
        self.serve(send_body=False)

    def serve(self, send_body):
        path = urlsplit(self.path).path
        if path in ("/", PREFIX.rstrip("/"), PREFIX + "zh-tw"):
            self.send_response(302)
            self.send_header("Location", PREFIX + "zh-tw/" if path == PREFIX + "zh-tw" else PREFIX)
            self.end_headers()
            return

        name = path[len(PREFIX):] or "index.html"
        if name == "zh-tw/":
            name += "index.html"
        if not path.startswith(PREFIX) or name not in FILES:
            self.send_error(404)
            return

        try:
            data = (ROOT / name).read_bytes()
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", FILES[name])
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if send_body:
            self.wfile.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Preview) as httpd:
        print(f"http://127.0.0.1:{httpd.server_port}{PREFIX}", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
