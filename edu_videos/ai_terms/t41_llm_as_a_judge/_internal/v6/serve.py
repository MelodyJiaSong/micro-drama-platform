from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

root=Path(__file__).resolve().parent
files={"index.html":"text/html","lab.html":"text/html","film.html":"text/html",
       "judge_lab.py":"text/plain","pairs.csv":"text/csv","results.txt":"text/plain",
       "tutorial.md":"text/markdown","kit.zip":"application/zip"}
class Reader(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        name="index.html" if path=="/" else path[1:]
        if self.headers.get("Host") not in ("127.0.0.1:8846","localhost:8846") or name not in files or not (root/name).is_file():
            self.send_error(404)
            return
        data=(root/name).read_bytes()
        self.send_response(200)
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Type",files[name]+"; charset=utf-8")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(data)))
        if name in ("judge_lab.py","pairs.csv","kit.zip","tutorial.md"):
            self.send_header("Content-Disposition","attachment; filename="+name)
        self.end_headers()
        self.wfile.write(data)

if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",8846),Reader).serve_forever()
