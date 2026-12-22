import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
from apps.api.routes.publisher__route import router


def test_publisher_gateway_streams_and_keeps_server_token(monkeypatch):
    seen = {}
    async def request(self, method, url, **kwargs):
        seen.update(method=method, url=url, headers=kwargs['headers'])
        body = b''.join([chunk async for chunk in kwargs['content']])
        assert body == b'media bytes'
        return httpx.Response(200, json={'asset_id': 'uploaded'})
    monkeypatch.setenv('PUBLISHER_URL', 'http://publisher:8772')
    monkeypatch.setenv('PUBLISHER_TOKEN', 'server-secret')
    monkeypatch.setattr(httpx.AsyncClient, 'request', request)
    app = FastAPI(); app.include_router(router)
    response = TestClient(app).post('/api/publisher/assets', content=b'media bytes', headers={'Content-Type': 'application/octet-stream'})
    assert response.status_code == 200
    assert seen['url'] == 'http://publisher:8772/api/publisher/assets'
    assert seen['headers']['Authorization'] == 'Bearer server-secret'
    assert 'server-secret' not in response.text


def test_publisher_unavailable(monkeypatch):
    monkeypatch.setenv('PUBLISHER_TOKEN_FILE', 'C:/missing-publisher-token')
    monkeypatch.delenv('PUBLISHER_TOKEN', raising=False)
    app = FastAPI(); app.include_router(router)
    response = TestClient(app).get('/api/publisher/tasks')
    assert response.status_code == 503
