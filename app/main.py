from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from urllib.parse import urlsplit


APP_DIR = Path(__file__).resolve().parent
FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/media/stockroom.webp": ("media/stockroom.webp", "image/webp"),
    "/media/parcel-poster.webp": ("media/parcel-poster.webp", "image/webp"),
    "/media/parcel-loop.mp4": ("media/parcel-loop.mp4", "video/mp4"),
}


class WebApp(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in FILES:
            self.send_error(404)
            return

        filename, content_type = FILES[path]
        body = (APP_DIR / filename).read_bytes()
        if content_type == "video/mp4" and self.headers.get("Range"):
            self.send_video_range(body, content_type)
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if content_type == "video/mp4":
            self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self.wfile.write(body)

    def send_video_range(self, body, content_type):
        size = len(body)
        match = re.fullmatch(r"bytes=([0-9]{0,15})-([0-9]{0,15})", self.headers["Range"])
        if match and any(match.groups()):
            first, last = match.groups()
            start = int(first) if first else max(size - int(last), 0)
            end = min(int(last), size - 1) if first and last else size - 1
            if 0 <= start <= end < size:
                chunk = body[start:end + 1]
                self.send_response(206)
                self.send_header("Content-Type", content_type)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(len(chunk)))
                self.end_headers()
                self.wfile.write(chunk)
                return

        self.send_response(416)
        self.send_header("Content-Range", f"bytes */{size}")
        self.send_header("Content-Length", "0")
        self.end_headers()


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8000), WebApp) as server:
        server.serve_forever()
