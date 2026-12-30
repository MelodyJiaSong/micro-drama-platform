import bpy,sys,json
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
target=sys.argv[sys.argv.index('--')+1:]
def first(ob,n):return next(r for r in ob.children if r.name.startswith(n))
def fmt(a):return tuple(round(x,3) for x in a)
def local(o,t=(0,0,0)):return o.matrix_world@Vector(t)
for pl in target:
 root=base/'sets'/pl;meta=json.loads((root/'scene.json').read_text('utf8'))
 bpy.ops.wm.open_mainfile(filepath=str(root/(pl+'.blend')),load_ui=False)
 s=bpy.context.scene
 for r in meta['cuts']:
  if r['sid']not in 'b06 b14 b15 c35 c41 c42 c36 e33 e34 e35 e36 a13'.split():continue
  s.frame_set((r['start']+r['end'])//2)
  print(r['sid'],r['start'],r['end'])
  heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','') and o.parent.parent.parent.scale.x>.1}
  for k,h in heads.items():
   b=h.parent;w=sorted([x for x in b.children if x.name.startswith('肩')and x.type=='EMPTY'],key=lambda t:-t.location.x)
   print(k,'M',fmt(local(h,(0,-.118,.001))),'P',fmt(local(b)),*[fmt(local(z))for z in w],'W',*[fmt(local(first(first(z,'肘'),'掌根')))for z in w])
  print('道具',[(o.name,fmt(local(o)))for o in s.objects if o.name.split('.')[0] in ['陶碗','桌面']and o.matrix_world.to_scale().x>.1][:10])
