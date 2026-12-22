from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from projects.rsi_content_agent.apps.api.container import Container
from projects.rsi_content_agent.apps.api.routes import router
from projects.rsi_content_agent.apps.api.routes import workspace__route
from projects.rsi_content_agent.libs.common.config import PROJECT, PORT

def create_app(container=None, worker_enabled=True):
    container = container or Container()
    container.wire(modules=[workspace__route])

    @asynccontextmanager
    async def lifespan(app):
        if worker_enabled:
            container.worker().start()
        yield
        if worker_enabled:
            container.worker().shutdown()

    app = FastAPI(title='生长 · 内容智能体', lifespan=lifespan)
    app.container = container

    @app.middleware('http')
    async def local_boundary(request: Request, call_next):
        hosts = {f'127.0.0.1:{PORT}', f'localhost:{PORT}', '[::1]:' + str(PORT)}
        host = request.headers.get('host', '')
        if host not in hosts:
            return JSONResponse({'detail': '仅允许本机地址访问'}, status_code=403)
        origin = request.headers.get('origin')
        if origin and origin not in {'http://' + h for h in hosts}:
            return JSONResponse({'detail': '拒绝跨站请求'}, status_code=403)
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            if request.headers.get('x-rsi-client') != 'local-ui' or request.headers.get('sec-fetch-site') == 'cross-site':
                return JSONResponse({'detail': '缺少同源客户端标识'}, status_code=403)
            if int(request.headers.get('content-length', '0')) > 100000:
                return JSONResponse({'detail': '请求过大'}, status_code=413)
        response = await call_next(request)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Cache-Control'] = 'no-store'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'"
        return response

    @app.exception_handler(ValueError)
    async def invalid(request, error):
        return JSONResponse({'detail': str(error)}, status_code=400)

    app.include_router(router)
    static = PROJECT / 'apps/ui/dist'
    if static.exists():
        app.mount('/', StaticFiles(directory=static, html=True), name='ui')
    return app

app = create_app()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=PORT, log_level='warning')

