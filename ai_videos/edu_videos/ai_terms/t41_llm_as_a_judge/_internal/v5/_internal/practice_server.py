"""Read-only local lab for t41. No directory browsing or arbitrary paths."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
port = 8841
routes = {
    '/': ('practice.html', 'text/html'),
    '/practice.html': ('practice.html','text/html'),
    '/_internal/lab.py': ('_internal/lab.py','text/plain'),
    '/zh': ('script.md','text/plain'),
    '/en': ('script.en.md','text/plain'),
    '/research.md': ('research.md','text/plain'),
}

class Lab(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if self.headers.get('Host') not in (f'127.0.0.1:{port}', f'localhost:{port}') or path not in routes:
            return self.send_error(404)
        name, mime = routes[path]
        content = (root / name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=UTF-8')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Content-Length',str(len(content)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        self.wfile.write(content)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1',port),Lab).serve_forever()

