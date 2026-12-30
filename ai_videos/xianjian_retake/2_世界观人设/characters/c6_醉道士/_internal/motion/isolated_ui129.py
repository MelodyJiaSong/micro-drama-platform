"""断联排查用的同版只读应用。只读现有索引，禁止登记和移除。"""
import os,json,time,hashlib
from pathlib import Path
root=Path.cwd().parents[1]
m=Path(__file__).resolve().parent
store=m/'checks/observed/navigation132'
dirname=store/'mirror'
dirname.mkdir(exist_ok=True)
port=int(os.environ['BACKEND_PORT'])
assert 15000<port<55000
assert root.name=='micro-drama-platform' and m.is_relative_to(root)
def write(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from apps.api.main import _build_container,create_app,PORT,HOST
import uvicorn
assert PORT==port and HOST=='127.0.0.1'
c=_build_container(True)
assert c.repo_root_path().resolve()==root.resolve()
app=create_app(c,serve_static=True)
@ app.middleware('http')
async def readonly(request,call_next):
    if request.method not in ('GET','HEAD','OPTIONS'):
        from fastapi.responses import Response
        return Response(status_code=405)
    return await call_next(request)
write(dirname/'server.json',dict(pid=os.getpid(),port=port,readOnly=True,index=digest(Path('apps/api/static/index.html')),start=time.time()))
uvicorn.run(app,host=HOST,port=port,access_log=False,log_level='warning',timeout_graceful_shutdown=1)
