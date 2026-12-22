"""HTTP transport to the independent publishing backend."""
import os
from pathlib import Path
import httpx


class PublisherClient:
    async def request(self, method: str, path: str, query: str, content, content_type: str | None):
        root = Path(os.environ.get('PUBLISHER_DATA_DIR', str(Path.home() / '.media_publisher')))
        file = Path(os.environ.get('PUBLISHER_TOKEN_FILE', str(root / 'client-token')))
        token = os.environ.get('PUBLISHER_TOKEN') or file.read_text(encoding='utf-8').strip()
        headers = {'Authorization': 'Bearer ' + token}
        if content_type:
            headers['Content-Type'] = content_type
        url = os.environ.get('PUBLISHER_URL', 'http://127.0.0.1:8772').rstrip('/')
        async with httpx.AsyncClient(timeout=1800, trust_env=False) as client:
            return await client.request(method, url + '/api/publisher/' + path,
                                        params=query, headers=headers, content=content)
