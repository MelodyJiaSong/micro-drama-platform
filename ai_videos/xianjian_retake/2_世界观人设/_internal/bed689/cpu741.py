"""使用同一勘景脚本与同一工程，专为繁忙的共享显卡选择 CPU。保留处理器类型与渲染时长。"""
import sys,runpy,json,hashlib,bpy,time
from pathlib import Path
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
import setup_room
v,site,*cards=sys.argv[sys.argv.index('--')+1:]
assert v in ('m50','m51') and site in ('yuhang','yuhang_after')
m=B/v; code=B/'still729.py'
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
report=m/'checks729'/('processor_'+site+'_'+str(int(time.time()))+'.jsonl')
def note(stage,**kwargs):
 row=dict(stage=stage,utc=time.time(),**kwargs)
 print(row,flush=True)
 with report.open('a',encoding='utf8')as log:log.write(json.dumps(row,ensure_ascii=False)+'\n')
def cpu(scene):
 scene.cycles.device='CPU'
 note('CPU',engine=scene.render.engine,threads=scene.render.threads,mode=scene.render.threads_mode)
 def start(s,*_):note('start',camera=s.camera.name,x=s.render.resolution_x,y=s.render.resolution_y,samples=s.cycles.samples)
 def end(s,*_):note('rendered',camera=s.camera.name)
 bpy.app.handlers.render_init.append(start)
 bpy.app.handlers.render_complete.append(end)
setup_room.gpu=cpu
note('begin',device='CPU',program=sha(code),wrapper=sha(Path(__file__)),project=sha(m/(site+'_689.blend')),views=cards or ['all'])
runpy.run_path(str(code),run_name='__main__')
note('end')
