import os,sys,math,hashlib,json
import bpy
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
def js(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pt(v):return [round(x,4)for x in v]
def local(o,x=(0,0,0)):return o.matrix_world@Vector(x)
def arms(body):
 return sorted([item for item in body.children if item.name.startswith('肩')and item.type=='EMPTY'],key=lambda x:-x.location.x)
def child(o,n):return next(x for x in o.children if x.name.startswith(n))
def describe(pl,ids):
 root=base/'sets'/pl
 obj=root/(pl+'.blend')
 me=js(root/'scene.json')
 assert sha(obj)==me['model']
 bpy.ops.wm.open_mainfile(filepath=str(obj),load_ui=False)
 s=bpy.context.scene
 cast={int(o.name[2:4]):child(o,'躯干')for o in s.objects if o.name.startswith('演员')and o.type=='EMPTY'and not o.parent}
 output={'model':me['model'],'shots':{}}
 for cue in me['cuts']:
  sid=cue['sid']
  if sid not in ids:continue
  pairs={int(k)for k in ids[sid]['actors']}
  rel={k:cast[k]for k in pairs}
  data=[]
  for j in range(9):
   f=round(cue['start']+j*(cue['end']-cue['start'])/8)
   s.frame_set(f);entry={'frame':f}
   for k,b in rel.items():
    a=arms(b)
    head=child(b,'头颈')
    entry[str(k)]={'face':pt(local(head,(0,-.103,.034))),'body':pt(local(b,(0,-.1,.243))),'n':pt(local(b.parent)),'w':[],'u':[],'g':[],'feet':[]}
    for side in (0,1):
     upper=a[side];fore=child(upper,'肘');wrist=child(fore,'掌根')
     grip=child(wrist,'握持位').scale.x>.1
     entry[str(k)]['u'].append(pt(local(upper)))
     entry[str(k)]['w'].append(pt(local(wrist)))
     entry[str(k)]['g'].append(pt(local(wrist,(0,0,-.065)if grip else(0,-.009,-.109))))
     thigh=sorted([item for item in b.parent.children if item.name.startswith('膝上')],key=lambda x:-x.location.x)[side]
     entry[str(k)]['feet'].append(pt(local(child(thigh,'胫'),(0,-.06,-.41))))
   data.append(entry)
  output['shots'][sid]=data
 (root/'proximity.json').write_text(json.dumps(output,ensure_ascii=False),'utf8')
 print(pl,len(output['shots']),flush=True)
shots=js(base/'timeline.json')
want=set(sys.argv[sys.argv.index('--')+1:])
for pl in dict.fromkeys(x['place']for x in shots if x['sid']in want):describe(pl,{x['sid']:x for x in shots if x['place']==pl and x['sid']in want})
