import bpy,sys,math,json
from mathutils import Vector
from pathlib import Path
base=Path(__file__).resolve().parent
def sub(o,name):return next(x for x in o.children if x.name.startswith(name))
def xyz(o):return tuple(round(e,3) for e in o)
for pl in ('home','guo','last'):
 p=base/'sets'/pl;meta=json.loads((p/'scene.json').read_text(encoding='utf8'))
 bpy.ops.wm.open_mainfile(filepath=str(p/(pl+'.blend')),load_ui=False);s=bpy.context.scene
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 for c in meta['cuts']:
  if c['sid']not in ('c19','c20','c24','c25','c26','f20'):continue
  print(c['sid'],c['start'],c['end'])
  s.frame_set((c['start']+c['end'])//2)
  for k,h in heads.items():
   if h.parent.parent.scale.x<.1:continue
   b=h.parent
   print(' actor',k,xyz(b.matrix_world.translation),'head',xyz(h.matrix_world.translation))
   for i,a in enumerate(sorted([o for o in b.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda x:-x.location.x)):
    w=sub(sub(a,'肘'),'掌根');gl=sub(w,'握持位')
    print('  arm',i,xyz(a.matrix_world.translation),xyz(gl.matrix_world.translation),'s',round(gl.scale.x,3),[(o.name,round(o.scale.x,2))for o in w.children if o.name.startswith('绿鞘短剑')])
  for o in s.objects:
   if o.matrix_world.to_scale().x<.1:continue
   if o.name.startswith(('绿鞘短剑','匕首'))or (c['sid']=='f20'and o.name.startswith('陶碗')):
    print('  item',o.name,o.parent.name if o.parent else '-',xyz(o.matrix_world.translation),xyz(o.matrix_world@Vector((0,0,.245))))
