"""在原有 m46 整楼副本上做局部院景修复。原工程、审查资料和对照机位均原样保留。"""
from pathlib import Path
import sys,json,shutil,hashlib,math,bpy
from mathutils import Vector as V
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from finish729 import verify,root,tag,read,centre
from revLight700 import sha,save,fingerprint
import canopy729,dress729,weather729,lodge,roomlib
def camera(s,layout,k,d,source):
 changes={}
 # Preserve the earlier angle as a separate, measurable station. The side view now faces the west cottage, matching the selected still.
 cam=s.objects.get('inn_side')
 if cam:
  old=cam.copy();old.data=cam.data.copy();old.name='院落旧侧向 · 遥看东墙'
  cam.users_collection[0].objects.link(old)
  eye=(10.819,-25.691,2.045);aim=(-1.568,-14.676,2.016);lens=19.68
  cam.location=eye;cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  changes=dict(previous=list(old.location),eye=list(eye),target=list(aim),lens=lens,match=old.name)
  if 'inn'in layout:
   rec=read(source/(k+'_innviews.json'))
   assert rec['side']==layout['inn']['views']['side']
   rec['survey_oldside']=dict(rec['side'],camera=old.name)
   rec['side'].update(eye=list(eye),target=list(aim),lens=lens)
   layout['inn']['views']['side']=rec['side']
   save(d/(k+'_innviews.json'),rec)
 return changes
def sigrows(s):
 return {o.name:[o.type,[round(z,5)for row in o.matrix_world for z in row],len(o.data.vertices)if o.type=='MESH'else 0,o.parent.name if o.parent else '']for o in s.objects if o.type!='LIGHT'}
def build(v,k):
 assert v in ['m47','m48','m49','m50','m51']and k in ('yuhang','yuhang_after')
 src=R/'m46';d=R/v;d.mkdir(exist_ok=True)
 for f in ('pins.json','store_pins.json','bed_module689.blend','store_module689.blend','continuous_grain.json','selection.json','variants.json','photo729.json'):
  if not (d/f).exists():shutil.copyfile(src/f,d/f)
  assert sha(src/f)==sha(d/f)
 file=src/(k+'_689.blend');dest=d/file.name;ref=read(src/(k+'_daylight.json'))
 assert not dest.exists() and sha(file)==ref['project']
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert s.name==k and len(s.objects)==37103
 layout=read(src/(k+'_layout.json'))
 roomlib.BASE=V((0,0,0));lodge.BASE=roomlib.BASE
 h=lodge.Theatre(s,s.name=='yuhang_after');h.card='inn'
 h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · inn')
 h.roots['inn']=h.root;h.anchors['inn']={}
 h.group('rain','庭院旧物与压檐苫草')
 info=dict(roots=dress729.work(s,h))
 canopy729.surfaceground(s,h)
 bpy.context.view_layer.update()
 info['materials']=canopy729.paint(s,h)
 h.group('ambient','街口与井边漫反射')
 canopy729.bounce(s,h)
 geo=h.group('far','雨后深巷');geo.name='逍 · 15 借景 · 墙后树影与枝梢'
 canopy729.grove(s,h)
 bpy.context.view_layer.update()
 info['side']=camera(s,layout,k,d,src)
 bpy.context.view_layer.update()
 for c,card in layout.items():
  for label,(n,*pos)in card['anchors'].items():assert math.dist(s.objects[n].location,pos)<.002,(label,n,pos,list(s.objects[n].location))
  for name,cam in card['views'].items():assert (s.objects[cam['camera']].location-V(cam['eye'])).length<.002,cam['camera']
 for p in src.glob(k+'_*.json'):
  if k=='yuhang'and p.name.startswith('yuhang_after_'):continue
  if p.name.endswith('views.json')or p.name==k+'_delta.json':
   if p.name!=k+'_innviews.json':shutil.copyfile(p,d/p.name)
 if read(src/(k+'_layout.json'))==layout:shutil.copyfile(src/(k+'_layout.json'),d/(k+'_layout.json'))
 else:save(d/(k+'_layout.json'),layout)
 sig=fingerprint(s);before=sigrows(s);bpy.context.preferences.filepaths.save_version=0
 s['院落 · 取景说明']='制片标高 0。X 向东，Y 向北，Z 向上。井东行走取 X 约 9.95 米，不从根须和洗衣盆上通过。向东沿街至 X=18.348 交接，门前向东南穿篱至横街。外借远景只作院景视野延伸。'
 print('SAVE',len(s.objects),sig,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False);s=bpy.context.scene;bpy.context.view_layer.update()
 if fingerprint(s)!=sig:
  after=sigrows(s)
  save(d/(k+'_mismatch.json'),{name:[before.get(name),after.get(name)]for name in before.keys()|after.keys()if before.get(name)!=after.get(name)})
 assert fingerprint(s)==sig and s.name==k
 packs={Path(bpy.path.abspath(lib.filepath)).name:hashlib.sha256(lib.packed_file.data).hexdigest()for lib in bpy.data.libraries}
 assert packs==ref['packs']
 changes=ref['changes'];changes['positions']=verify(s);changes['court']=info
 scripts={p.name:sha(p)for p in [Path(__file__),R/'weather729.py',R/'dress729.py',R/'canopy729.py']}
 save(d/(k+'_daylight.json'),dict(original=sha(file),project=sha(dest),objects=len(s.objects),geometry=sig,profile='井院雨后材质、南巷返光与东口收景',program=scripts[Path(__file__).name],programs=scripts,packs=packs,desk=sha(d/(k+'_layout.json')),controls=ref['controls'],changes=changes,originalWalk=ref['originalWalk']))
 print('READY',k,sha(dest),flush=True)
if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:])

