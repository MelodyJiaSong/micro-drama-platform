"""以保存后原模型出勘景证明，不使用此脚本的任何图片作为出片输入。"""
import sys,bpy,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;sys.path.insert(0,str(W))
from setup_room import gpu
from roomlib import digest,save,V
ver,k,tag,scale,spp,kind,*items=sys.argv[sys.argv.index('--')+1:]
scale=int(scale);spp=int(spp)
folder=W/ver;dest=folder/'inspection'/tag;dest.mkdir(parents=True,exist_ok=True)
def read(q):return json.loads((folder/q).read_bytes())
site=read(k+'_site.json');cam=read(k+'_map.json')
cfg=folder/(k+'.blend')
assert site["project"]==digest(cfg) and site["layout"]==digest(folder/(k+'_map.json'))
bpy.ops.wm.open_mainfile(filepath=str(cfg))
s=bpy.context.scene;assert s.name==k
if kind=='gpu':gpu(s)
else:
 s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=int(kind)
s.render.resolution_percentage=100;s.cycles.samples=spp;s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.cycles.max_bounces=5 if spp>=12 else 3;s.cycles.diffuse_bounces=3 if spp>=12 else 2
for token in items:
 a,b=token.split(':')
 for key in (['front','reverse','side','wide','plan'] if b=='five' else b.split(',')):
  if (folder/'superseded.txt').exists():raise SystemExit("已换版")
  rec=cam[a]['views'][key];name=a+'_'+key;img=dest/(name+'.jpg');audit=dest/(name+'.json')
  if img.exists() and audit.exists():
   prev=json.loads(audit.read_bytes());assert prev['project']==site['project'] and prev['image']==digest(img);continue
  o=s.camera=s.objects[rec['camera']];assert o.type=='CAMERA'
  assert (o.location-V(rec['eye'])).length<.00001
  s.render.resolution_x=scale;s.render.resolution_y=round(scale*rec['ratio'])
  s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.image_settings.color_mode='RGB';s.render.filepath=str(img)
  bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True)
  save(audit,dict(project=site['project'],layout=site['layout'],instance=k,camera=o.name,eye=rec['eye'],target=rec['target'],lens=o.data.lens,near=o.data.clip_start,width=scale,height=s.render.resolution_y,samples=spp,image=digest(img)))
  print('RENDERED',name,flush=True)

