from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import re

ROOT = Path(__file__).resolve().parents[2]

class RangeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = self.translate_path(self.path)
        if not Path(path).is_file():
            return super().send_head()
        file = open(path, "rb")
        size = os.fstat(file.fileno()).st_size
        start, end = 0, size - 1
        status = 200
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if match:
            start = int(match.group(1))
            if match.group(2):
                end = min(int(match.group(2)), end)
            if start >= size or start > end:
                self.send_error(416, "Requested Range Not Satisfiable")
                file.close()
                return None
            status = 206
        self.send_response(status)
        self.send_header("Content-type", self.guess_type(path))
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        file.seek(start)
        remaining = end - start + 1
        while remaining:
            chunk = file.read(min(64 * 1024, remaining))
            if not chunk:
                break
            try:
                self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                break
            remaining -= len(chunk)
        file.close()
        return None

    def log_message(self, fmt, *args):
        pass

ThreadingHTTPServer(("127.0.0.1", 18766), RangeHandler).serve_forever()
