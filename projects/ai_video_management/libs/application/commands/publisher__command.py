import httpx
from libs.infrastructure.clients.publisher__client import PublisherClient


class PublisherCommand:
    async def forward(self, method: str, path: str, query: str, content, content_type: str | None):
        try:
            response = await PublisherClient().request(method, path, query, content, content_type)
            return response.status_code, response.content, response.headers.get('content-type', 'application/json')
        except (OSError, httpx.HTTPError):
            return 503, '{"detail":"发布服务未连接，请启动 media_publisher_service。"}'.encode('utf-8'), 'application/json'
