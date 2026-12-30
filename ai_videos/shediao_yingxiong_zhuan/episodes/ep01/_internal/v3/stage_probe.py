import bpy,json,sys
from pathlib import Path
base=Path(__file__).resolve().parent
timeline=json.loads((base/'timeline.json').read_text('utf8'))
def part(o,t):
 return next(a for a in o.children if a.name.startswith(t))
def V(x):return [round(a,3)for a in x]
def C(x):return V(x.matrix_world.translation)
def R(x):return V(x.rotation_euler)
def check(pl,sids,at=.5):
 d=base/'sets'/pl
 bpy.ops.wm.open_mainfile(filepath=str(d/(pl+'.blend')),load_ui=False)
 meta=json.loads((d/'scene.json').read_text('utf8'))
 s=bpy.context.scene
 heads={int(o['portrait']):o.parent for o in s.objects if o.get('portrait','')}
 for cp in meta['cuts']:
  if cp['sid'] not in sids:continue
  t=next(q for q in timeline if q['sid']==cp['sid'])
  f=round(cp['start']+at*(cp['end']-cp['start']));s.frame_set(f)
  print(cp['sid'],f)
  for k in t['actors']:
   h=heads.get(int(k))
   if h is None:continue
   b=h.parent;root=b.parent
   print(k,'r',C(root),R(root),'body',C(b),R(b),'head',C(h),R(h))
   for j,a in enumerate(sorted([o for o in b.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda t:-t.location.x)):
    v=part(a,'肘');w=part(v,'掌根')
    print(' ',j,'s',C(a),'w',C(w),[x.name for x in w.children if x.type=='EMPTY'and x.scale.x>.1])
sids=sys.argv[sys.argv.index('--')+1:]
for pl in sorted(set(q['place'] for q in timeline if q['sid']in sids)):check(pl,sids)
