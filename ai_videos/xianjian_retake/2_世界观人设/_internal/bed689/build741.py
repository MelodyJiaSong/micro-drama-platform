"""从可查证的 m50 接续余杭客栈。只保留通过实体范围和再打开核验的项目。"""
import bpy,sys,json,math,hashlib,shutil,collections,os
from array import array
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent;sys.path.insert(0,str(B))
import balance741,optics741,linen741,botany741,stilllife741,dawn741,meter741
from finishCourtyard729 import sigrows
from finish729 import verify,read
from refreshLib741 import packs
from revLight700 import sha,save,fingerprint
def append(d,f,data):
 p=d/f
 if p.exists():
  assert read(p)==json.loads(json.dumps(data,ensure_ascii=False)),f
 else:save(p,data)
def vertexcheck(s):
 # 同时校验无关物件的顶点和面角。变换、父物件和网格名分别复核。
 cache={};out={}
 for o in s.objects:
  if o.type!='MESH':continue
  mesh=o.data;key=mesh.as_pointer()
  if key not in cache:
   co=array('f',[0.])*(len(mesh.vertices)*3);lp=array('i',[0])*len(mesh.loops)
   mesh.vertices.foreach_get('co',co);mesh.loops.foreach_get('vertex_index',lp)
   cache[key]=hashlib.sha256(co.tobytes()+lp.tobytes()).hexdigest()
  out[o.name]=cache[key]
 return out
def meshstamp(r):
 return hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def actualviews(s,layout):
 for c,item in layout.items():
  for label,(n,*a)in item['anchors'].items():
   assert n in s.objects and math.dist(s.objects[n].location,a)<.002,(c,label,n,a,s.objects[n].location if n in s.objects else None)
  for key,view in item['views'].items():
   cam=s.objects[view['camera']]
   assert math.dist(cam.location,view['eye'])<.002,(c,key,view)
   if cam.data.type=='ORTHO':continue
   dv=cam.matrix_world.to_quaternion()@V((0.,0.,-1.))
   assert abs(cam.data.lens-view['lens'])<.002 and dv.dot((V(view['target'])-cam.location).normalized())>.9998,(c,key,dv,cam.data.lens,view)
def setupcams(s,src,k,config,desk):
 files={};edits={};moved={};lookup={}
 for f in src.glob(k+'_*views.json'):
  if k=='yuhang'and f.name.startswith('yuhang_after_'):continue
  key=f.stem[len(k)+1:-len('views')]or'bed';lookup[key]=f.name
  files[f.name]=read(f)
 assert set(desk)<=set(lookup)
 for combo,slot in config['settings'].items():
  c,angle=combo.split('_',1)
  if c not in lookup:continue
  view=files[lookup[c]][angle]
  o=s.objects[view['camera']]
  old=dict(view);balance741.pivot(s,view,*slot['position'])
  if slot.get('degrees'):
   # 曲面取景仅用于大堂两向，不改变镜头空间、服务动线或入口门扇。实体透视补机位仍可用。
   lens=dawn741.cylinder(o,slot['degrees'])
   o['取景方法']='中心柱面 · %.1f°。保持立柱竖直。用 Cycles 渲染或按 F12 查看完整水平视野。'%slot['degrees']
   moved[o.name]=lens
  if c in desk and angle in desk[c]['views']:
   assert desk[c]['views'][angle]['camera']==view['camera']
   desk[c]['views'][angle]=view.copy()
  edits[o.name]=dict(before=old,after=view.copy())
 # 变景也完整保留同一批未登记的客房机位，使全楼从原点进入的结构一致。
 if k=='yuhang_after':
  normal=read(src/'yuhang_layout.json')
  for combo,slot in config['settings'].items():
   c,angle=combo.split('_',1)
   if c in lookup or c not in normal or angle not in normal[c]['views']:continue
   origin=normal[c]['views'][angle];nm=origin['camera']
   cam=s.objects.get('after_'+nm)or s.objects.get(nm)
   if not cam:continue
   v={**origin,'camera':cam.name}
   old=dict(v);balance741.pivot(s,v,*slot['position']);edits[cam.name]=dict(before=old,after=v.copy())
 for key,name in lookup.items():
  if '取景_'+key in s:s['取景_'+key]=json.dumps(files[name],ensure_ascii=False)
 if k=='yuhang_after':
  for key in set(read(src/'yuhang_layout.json'))-set(lookup):
   prop='取景_'+key
   if not s.get(prop):continue
   rows=json.loads(s[prop])
   for angle,view in rows.items():
    label=view['camera']
    if label in edits:rows[angle]=edits[label]['after'].copy()
   s[prop]=json.dumps(rows,ensure_ascii=False)
 if 'inn'in desk:
  pin=desk['inn']['anchors']['巷尾乔木6'];p=s.objects[pin[0]]
  pin[1:]=[round(x,6)for x in p.location]
  assert abs(pin[1]-1.958)<.002
 bpy.context.view_layer.update()
 actualviews(s,desk)
 return files,edits,moved
def finish(s,ref,prior,delta,new,src):
 a=prior['assignment'];changes={}
 for n in delta['linen741']['jars']['retired']:
  if n not in a:continue
  mat=a.pop(n);changes[n]=[mat,None]
  tag='粗釉'if '粗釉'in mat else'旧柜'if '旧柜'in mat else None
  assert tag;prior['counts'][tag]-=1;prior['rooms']['hall']-=1
 for n in delta['linen741']['glaze']['ironware']:
  if n in a:
   mat=s.objects[n].material_slots[0].material.name;changes[n]=[a[n],mat];a[n]=mat
 assert len(a)==sum(prior['counts'].values())==sum(prior['rooms'].values())
 prior['shaderCount']=len(set(a.values()))
 prior['new']+=sorted(new)
 prior['source']=ref['project'];prior['originalGeometry']=ref['geometry']
 prior['inherited']=dict(finish=ref['finish'],name=src.name,source=ref['original'])
 prior['current']=dict(lights={n:round(o.data.energy,6)for o in s.objects if o.type=='LIGHT' for n in [o.name]},assignmentChanges=changes)
 return prior
def make(root,v,k):
 assert v in ('m51','m52','m53') and k in ('yuhang','yuhang_after')
 d=B/v;src=B/'m50';d.mkdir(exist_ok=True)
 temp=Path(root).resolve()
 assert temp==Path('.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713').resolve()
 stage=temp/'tones/m51'/k;file=stage/'changed.blend';inputData=read(stage/'input.json')
 base=src/(k+'_689.blend');dest=d/base.name
 a=read(src/(k+'_daylight.json'));art=read(src/(k+'_finish.json'));desk=read(src/(k+'_layout.json'))
 assert not dest.exists() and not (d/(k+'_daylight.json')).exists()
 assert sha(base)==a['project']==inputData['from'] and a['desk']==sha(src/(k+'_layout.json'))
 assert inputData['program']==sha(B/'pack741.py') and inputData['updates']==sha(d/'roomtone.json')
 assert a['finish']==sha(src/(k+'_finish.json')) and sha(file)==inputData['staged']
 assert all(sha(d/f)==digest for f,digest in inputData['packs'].items())
 assert all(sha(B/f)==digest for f,digest in a['programs'].items())
 names=['build741.py','kindling741.py','roomtone741.py','refreshLib741.py','pack741.py','grain692.py','proofLight741.py','balance741.py','optics741.py','linen741.py','dawn741.py','botany741.py','stilllife741.py','meter741.py','finish729.py','revLight700.py']
 config=read(d/'camera741.json')
 for program in config.get('finish',[]):names.append(program+'.py')
 scripts={**a['programs'],**{name:sha(B/name)for name in names}}
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert s.name==k and packs()==inputData['packs'] and len(s.objects)==a['objects']==inputData['objects']
 before=sigrows(s);points=vertexcheck(s);changes={}
 print('PREP',k,len(points),len(before),flush=True)
 for mod in [balance741,optics741,linen741,dawn741,stilllife741,meter741,botany741]+[__import__(name)for name in config.get('finish',[])]:
  changes[mod.__name__]=mod.adjust(s);print('APPLIED',mod.__name__,flush=True)
 files,edited,pano=setupcams(s,src,k,config,desk)
 print('CAMERAS',len(files),len(edited),list(pano),flush=True)
 after=sigrows(s);points2=vertexcheck(s)
 retire=set(before)-set(after);new=set(after)-set(before)
 clothes=changes['linen741'];plants=changes['botany741']
 assert retire==set(clothes['jars']['retired']) and not new,(retire,new)
 moved={n for n in set(before)&set(after)if before[n][1]!=after[n][1]}
 straw={n for n in before if n.split('.')[0]=='草苫束'}
 assert len(straw)==256
 motion=set(plants['tree']['pieces'])|set(clothes['jars']['moves'])|straw|set(edited)
 assert not moved-motion,sorted(moved-motion)[:41]
 revised={n for n in set(points)&set(points2)if points[n]!=points2[n]}
 allowed={'树后密篁','巷边草和井缝草','砖隙春草','西舍 · 逐层苫芦'}|set(clothes['fabric'])|set(clothes['glaze']['openings'])|set(changes['stilllife741'])
 assert not revised-allowed,sorted(revised-allowed)[:26]
 assert not {n for n in set(before)&set(after)if before[n][0]!=after[n][0]or before[n][3]!=after[n][3]}
 print('AUDIT',len(moved),len(revised),len(retire),flush=True)
 art=finish(s,a,art,changes,new,src)
 s['前院布置']='站在街心面向北边客栈，井和洗衣盆在东侧，草苫小舍在西侧。老樟根部和井栏之间保留行走线。'
 s['沿街乔木']='巷尾第六株位于 X 1.958、Y −31.615 米。枝、干及根须同移。'
 s['拍摄补充']='大堂正、反向为中心柱面宽景。柜台、东席、斜向和楼梯转身使用透视机位。正式参考取剧级资产登记的生成原片。'
 s['货架与茶桌']='柜后最高格七坛红封。黑提壶在北，净瓶在南。中席四只茶杯。'+('西南一杯倒、茶渍，南凳向外倒。' if k.endswith('after')else'杯凳均立。')
 s['复核版本']=v
 for n,mat in art['assignment'].items():assert s.objects[n].material_slots[0].material.name==mat,n
 coeff=verify(s);sig=fingerprint(s)
 tempDest=stage/(v+'_bake.blend')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(tempDest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(tempDest),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert s.name==k and sigrows(s)==after and fingerprint(s)==sig
 assert packs()==inputData['packs'] and verify(s)==coeff
 assert vertexcheck(s)==points2
 for n,mat in art['assignment'].items():assert s.objects[n].material_slots[0].material.name==mat,n
 for n,r in pano.items():
  cam=s.objects[n]
  assert cam.data.type=='PANO'and cam.data.panorama_type=='CENTRAL_CYLINDRICAL'
  assert abs(cam.data.central_cylindrical_range_u_max-r['u'][1])<.0001
 actualviews(s,desk);meter741.test(s)
 assert all(sha(B/f)==digest for f,digest in scripts.items())
 correction=dict(revision=v,staging=inputData,camera=sha(d/'camera741.json'),cylindrical=pano,views=edited,operations=changes,geometry=dict(before=meshstamp(points),after=meshstamp(points2),moved=sorted(moved),retired=sorted(retire),reshaped=sorted(revised),static=len(set(points)-(revised|moved|retire))))
 append(d,k+'_correction.json',correction)
 for name,rows in files.items():append(d,name,rows)
 append(d,k+'_layout.json',desk);append(d,k+'_finish.json',art)
 shutil.copyfile(src/(k+'_delta.json'),d/(k+'_delta.json'))
 diff=a['changes'];diff['positions']=coeff
 diff['inside']={n:q for n,q in art.items()if n not in ('assignment','new','kitchen','current')}
 diff['current']=dict(log=sha(d/(k+'_correction.json')),normal=not k.endswith('_after'),topRow=len(clothes['jars']['centres']),tree=plants['tree']['x'])
 shutil.copyfile(tempDest,dest);assert sha(dest)==sha(tempDest)
 record=dict(original=sha(base),project=sha(dest),objects=len(s.objects),geometry=sig,profile='院落雨歇与阁上斜照',program=scripts[Path(__file__).name],programs=scripts,packs=packs(),desk=sha(d/(k+'_layout.json')),controls=a['controls'],changes=diff,originalWalk=a['originalWalk'],finish=sha(d/(k+'_finish.json')),correction=diff['current']['log'])
 append(d,k+'_daylight.json',record)
 print('READY',k,record['project'],flush=True)
if __name__=='__main__':make(*sys.argv[sys.argv.index('--')+1:])
