"""Dev/e2e static server: one origin, three mounts, CORS on, HTTP Range supported.

    /            -> harness/pages
    /widget-dist -> widget/dist
    /published   -> $PUBLISHED_DIR (default: data/published)

Python's built-in http.server ignores Range headers, but PMTiles needs them,
so single-range support is added here. Not for production use.
"""

from __future__ import annotations

import argparse
import functools
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "harness" / "pages"
MOUNTS = {
    "/published/": Path(os.environ.get("PUBLISHED_DIR", ROOT / "data" / "published")).resolve(),
    "/widget-dist/": ROOT / "widget" / "dist",
}
RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = unquote(urlparse(path).path)
        for prefix, target in MOUNTS.items():
            if clean.startswith(prefix):
                candidate = (target / clean[len(prefix) :]).resolve()
                if candidate == target or target in candidate.parents:
                    return str(candidate)
                return str(PAGES / "__forbidden__")  # path traversal attempt -> 404
        return super().translate_path(path)

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self) -> None:
        header = self.headers.get("Range")
        fs_path = Path(self.translate_path(self.path))
        match = RANGE_RE.fullmatch(header.strip()) if header else None
        if match and fs_path.is_file():
            size = fs_path.stat().st_size
            first, last = match.groups()
            if first == "" and last != "":  # suffix range: last N bytes
                start, end = max(size - int(last), 0), size - 1
            else:
                start = int(first or 0)
                end = min(int(last), size - 1) if last else size - 1
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            length = end - start + 1
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(str(fs_path)))
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            with fs_path.open("rb") as f:
                f.seek(start)
                self.wfile.write(f.read(length))
            return
        super().do_GET()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--host", default="0.0.0.0")
    args = parser.parse_args()
    handler = functools.partial(Handler, directory=str(PAGES))
    print(f"harness: http://localhost:{args.port}/light.html  published={MOUNTS['/published/']}")
    ThreadingHTTPServer((args.host, args.port), handler).serve_forever()


if __name__ == "__main__":
    main()
