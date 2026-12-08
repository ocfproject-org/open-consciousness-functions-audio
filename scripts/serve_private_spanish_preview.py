"""Serve a verified staged site with one in-memory preview overlay, loopback only."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from render_private_spanish_preview import ROUTE, render
from validate_website_locale_publication import validate_website_locale_publication

PREVIEW_URL = f"/{ROUTE}/es/nutricia/"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    if not (args.stage / "catalog.json").is_file() or not (
        args.stage / "functions/OCF-BOD-010/index.html"
    ).is_file():
        parser.error("An existing generated website preview is required")
    validate_website_locale_publication(args.stage)
    with args.script.open("rb") as script:
        page = render(script.read(128 * 1024 + 1)).encode()

    class PreviewHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path != PREVIEW_URL:
                return super().do_GET()
            self._preview_headers()
            self.wfile.write(page)

        def do_HEAD(self):
            if self.path != PREVIEW_URL:
                return super().do_HEAD()
            self._preview_headers()

        def _preview_headers(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.end_headers()

    handler = partial(PreviewHandler, directory=str(args.stage))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        print(f"http://127.0.0.1:{server.server_port}{PREVIEW_URL}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
