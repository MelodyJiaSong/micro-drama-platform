"""The gateway has no provider or shared-filesystem dependencies."""
import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
from apps.api.routes import tool__route

def test_gateway_forwards_audio_range_and_server_auth(monkeypatch):
    monkeypatch.setenv('MEDIA_SERVICE_TOKEN','fixture-private-token')
    real_client=httpx.AsyncClient
    seen=[]
    def respond(request):
        seen.append(request)
        return httpx.Response(206,content=b'audio',headers={'Content-Type':'audio/mpeg','Content-Range':'bytes 0-4/9'})
    monkeypatch.setattr(tool__route.httpx,'AsyncClient',lambda **kwargs:real_client(**kwargs,transport=httpx.MockTransport(respond)))
    app=FastAPI();app.include_router(tool__route.router)
    response=TestClient(app).get('/api/tools/artifact?submit_id=fixture&name=voice.mp3',headers={'Range':'bytes=0-4'})
    assert response.status_code==206 and response.content==b'audio'
    assert seen[0].headers['authorization']=='Bearer fixture-private-token'
    assert seen[0].headers['range']=='bytes=0-4'
    assert 'fixture-private-token' not in str(response.headers)

def test_gateway_reports_service_unavailable(monkeypatch):
    real_client=httpx.AsyncClient
    def fail(request): raise httpx.ConnectError('offline',request=request)
    monkeypatch.setattr(tool__route.httpx,'AsyncClient',lambda **kwargs:real_client(**kwargs,transport=httpx.MockTransport(fail)))
    app=FastAPI();app.include_router(tool__route.router)
    assert TestClient(app).get('/api/tools/voice-models').status_code==503


def test_video_generate_requires_checklist_before_proxy(monkeypatch):
    def forbidden(**kwargs): raise AssertionError('must not contact generation service')
    monkeypatch.setattr(tool__route.httpx,'AsyncClient',forbidden)
    app=FastAPI();app.include_router(tool__route.router)
    response=TestClient(app).post('/api/tools/generate',json={'kind':'video','prompt':'test'})
    assert response.status_code == 409
    assert response.json()['detail']['kind'] == 'production_checklist_required'


def test_unknown_prepared_submission_is_not_forwarded(monkeypatch):
    def forbidden(**kwargs): raise AssertionError('must not contact generation service')
    monkeypatch.setattr(tool__route.httpx,'AsyncClient',forbidden)
    app=FastAPI();app.include_router(tool__route.router)
    response=TestClient(app).post('/api/tools/jimeng/submit',json={'submit_id':'00110011-1111-2222-3333-444444444444','mode':'audio'})
    assert response.status_code == 409
