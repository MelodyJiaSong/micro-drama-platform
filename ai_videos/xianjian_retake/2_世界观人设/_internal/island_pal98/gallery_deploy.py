"""仅同步勘景静态文件。保留管理站脚本策略及其余所有已部署文件。"""
import hashlib,subprocess,re,json,os
from pathlib import Path
root=Path(__file__).resolve().parent
src=Path('projects/ai_video_management/apps/ui/public/xianjian-island-98')
dist=Path('projects/ai_video_management/apps/api/static/xianjian-island-98')
receipt=root/'reconciliation/navigation/gallery_deploy.json'
before=json.loads(receipt.read_bytes())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file()else None
def send(p,data,was):
    if p.is_file() and p.read_bytes()==data:return
    tmp=p.with_suffix(p.suffix+'.rnew')
    assert not tmp.exists()
    tmp.write_bytes(data)
    assert sha(p)==was,(p,was,sha(p))
    os.replace(tmp,p)
htm=src/'index.html';js=src/'gallery.js'
html=htm.read_bytes()
if b'<script>'in html:
    assert sha(htm)==before['sha256'] and not js.is_file()
    match=re.search(b'<script>(.+?)</script>',html,re.S)
    send(js,match[1].strip()+b'\n',None)
    send(htm,html[:match.start()]+b'<script src="./gallery.js"></script>'+html[match.end():],before['sha256'])
assert b'<script>'not in htm.read_bytes()and b'src="./gallery.js"'in htm.read_bytes()
assert htm.read_bytes().count(b'id="project-navigation"')==1
subprocess.run(['node','--check',str(js)],check=True)
dist.mkdir(exist_ok=True)
for name,k in [('gallery.js','js'),('index.html','sha256')]:
    send(dist/name,(src/name).read_bytes(),before.get(k))
    assert sha(src/name)==sha(dist/name)
data=dict(sha256=sha(htm),js=sha(js),source=htm.as_posix(),path=(dist/'index.html').as_posix())
send(receipt,json.dumps(data,ensure_ascii=False,indent=2).encode('utf8'),sha(receipt))
print(data,flush=True)
