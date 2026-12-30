from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector
o=Path(__file__).resolve().parent
b=o.parent
def sha(f):
 with f.open('rb') as fp: return hashlib.file_digest(fp,'sha256').hexdigest()
def vec(v):
 return [round(x,5)for x in v]
for ver,key in [('m42','yuhang'),('m42','yuhang_after'),('m38','yuhang')]:
 m=b/ver; f=m/(key+'_689.blend');x=m/(key+'_layout.json')
 h=sha(f); layout=json.loads(x.read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 print(ver,key,h,len(s.objects),flush=True)
 obs={}
 for obj in s.objects:
  if obj.type in ('LIGHT','CAMERA'):continue
  t=obj.matrix_world
  v=[t@Vector(a) for a in obj.bound_box]
  low=vec(map(min,zip(*v)));hi=vec(map(max,zip(*v)))
  obs[obj.name]=[low,hi,vec(t.translation),vec(t.to_euler()),bool(obj.hide_render),len(obj.data.vertices) if obj.type=='MESH' else 0]
 check={}
 for room,entry in layout.items():
  if room=='inn':continue
  check[room]={}
  for name,row in entry['anchors'].items():
   n,*pos=row; found=obs.get(n)
   check[room][name]={'input':row,'data':found,'aligned':bool(found and math.dist(found[2],pos)<.001)}
   if not check[room][name]['aligned']:print('OFF',room,name,n,pos,found and found[2])
 out=dict(project=str(f),project_sha=h,layout_sha=sha(x),blender=bpy.app.version_string,unit=s.unit_settings.system,scale=s.unit_settings.scale_length,count=len(s.objects),anchors=check)
 (o/(ver+'_'+key+'_source.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False),'utf8')
 (o/(ver+'_'+key+'_observed.json')).write_text(json.dumps(obs,ensure_ascii=False),'utf8')
 assert h==sha(f)
