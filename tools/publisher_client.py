"""制作侧 HTTP 交付客户端；平台实现和发布账本位于 media_publisher_service。"""
from __future__ import annotations

import json
import os
from pathlib import Path
import uuid
import urllib.request


class PublisherClient:
    def __init__(self) -> None:
        self.url = os.environ.get('PUBLISHER_URL', 'http://127.0.0.1:8772').rstrip('/')
        root = Path(os.environ.get('PUBLISHER_DATA_DIR', str(Path.home() / '.media_publisher')))
        path = Path(os.environ.get('PUBLISHER_TOKEN_FILE', str(root / 'client-token')))
        self.token = os.environ.get('PUBLISHER_TOKEN') or path.read_text(encoding='utf-8').strip()

    def request(self, method: str, path: str, payload: dict | None = None):
        body = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(self.url + '/api/publisher/' + path, data=body, method=method,
            headers={'Authorization': 'Bearer ' + self.token, 'Content-Type': 'application/json'})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=120) as response:
            return json.load(response)

    def asset(self, path: Path) -> dict:
        # Stream multipart through http.client so multi-GB videos never load into RAM.
        import http.client
        from urllib.parse import urlsplit
        url = urlsplit(self.url)
        connection_type = http.client.HTTPSConnection if url.scheme == 'https' else http.client.HTTPConnection
        connection = connection_type(url.hostname, url.port, timeout=1800)
        boundary = uuid.uuid4().hex
        name = 'asset' + path.suffix.lower()
        prefix = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
                  'Content-Type: application/octet-stream\r\n\r\n').encode()
        suffix = f'\r\n--{boundary}--\r\n'.encode()
        try:
            connection.putrequest('POST', url.path.rstrip('/') + '/api/publisher/assets')
            connection.putheader('Authorization', 'Bearer ' + self.token)
            connection.putheader('Content-Type', 'multipart/form-data; boundary=' + boundary)
            connection.putheader('Content-Length', str(len(prefix) + path.stat().st_size + len(suffix)))
            connection.endheaders()
            connection.send(prefix)
            with path.open('rb') as file:
                while chunk := file.read(1024 * 1024):
                    connection.send(chunk)
            connection.send(suffix)
            response = connection.getresponse()
            data = json.loads(response.read())
            if response.status >= 400:
                raise RuntimeError(str(data))
            return data
        finally:
            connection.close()
