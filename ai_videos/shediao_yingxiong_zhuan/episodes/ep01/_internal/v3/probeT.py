import bpy,json,sys
from pathlib import Path
base=Path(__file__).resolve().parent
timeline=json.loads((base/'timeline.json').read_text('utf8'))
def part(o,t):
 return next(a for a in o.children if a.name.startswith(t))
def V(x):return [round(a,3)for a in x]
def C(x):return V(x.matrix_world.translation)
def R(x):return V(x.rotation_euler)
def check(pl,sids):
 d=base/'sets'/pl
 bpy.ops.wm.open_mainfile(filepath=str(d/(pl+'.blend')),load_ui=False)
 meta=json.loads((d/'scene.json').read_text('utf8'))
 s=bpy.context.scene
 heads={int(o['portrait']):o.parent for o in s.objects if o.get('portrait','')}
 sample={};details={};inventory={}
 for o in s.objects:
  if any(t in o.name for t in ['枪','刀','弓','箭','索','坐骑','绳','腰牌','金壶','火舌','余烬','日光','枯','篱','系','鸡','铜锁','门板','水波','水面','武器','兵器','双戟','羽翎','风雪','柳叶','缰','纸','蹄','骑手','重心','烟','靶','白马','村舍','站脚','血','地表','伤','枣红','铜钱','雪松','桃','背带','戟']):
   if o.name.count('.') and o.name[-3:].isdigit() and int(o.name[-3:])>10:continue
   inventory[o.name]=[o.type,o.parent.name if o.parent else None,V(o.location),V(o.dimensions),[slot.material.name for slot in o.material_slots if slot.material][:4]]
   if o.type in ('EMPTY','CURVE','MESH')and o.parent:
    p=o
    while p.parent:p=p.parent
    if p.name.startswith('演员')or o.name.startswith(('枪','弓','箭','槍','杨家枪','火舌','马头','坐骑','弓','羽箭')):details[o.name]=o
   if not o.parent and o.type=='EMPTY':details[o.name]=o
 for cp in meta['cuts']:
  if cp['sid'] not in sids:continue
  t=next(q for q in timeline if q['sid']==cp['sid']);mats=[]
  for t0 in [0,.25,.5,.75,1]:
   f=round(cp['start']+t0*(cp['end']-cp['start']));s.frame_set(f)
   r={'f':f,'prop':{nam:[C(o),V(o.matrix_world.to_quaternion())] for nam,o in details.items() if o.matrix_world.to_scale()[0]>.03 and not o.hide_render}}
   for k in t['actors']:
    h=heads.get(int(k))
    if h is None:continue
    b=h.parent;root=b.parent
    rec={'body':[C(b),R(b)],'base':[C(root),R(root)],'head':[C(h),R(h)]}
    for j,a in enumerate(sorted([o for o in b.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda t:-t.location.x)):
     v=part(a,'肘');w=part(v,'掌根')
     rec[str(j)]=[C(a),C(v),C(w),[x.name for x in w.children if x.type=='EMPTY'and x.scale.x>.1]]
    r[k]=rec
   mats.append(r)
  sample[cp['sid']]=mats
 (base/'qc'/('probe_'+pl+'.json')).write_text(json.dumps(dict(actors=sample,objects=inventory),ensure_ascii=False,indent=1),'utf8')
 print('POSE',pl,len(sample),flush=True)
sids=sys.argv[sys.argv.index('--')+1:] or [s['sid']for s in timeline if s['place'] in 'snow raid road pine turn yard bank grove shut market journey'.split()]
for pl in sorted(set(q['place'] for q in timeline if q['sid']in sids),key=lambda p:'snow raid road pine turn yard bank grove shut market journey'.index(p)):check(pl,sids)
