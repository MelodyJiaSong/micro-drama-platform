"""在 m36 的卧房、柴房原件上修正机关合板、抽屉和李大娘房砖面。只在新目录装配。"""
from pathlib import Path
import sys,shutil,json,math
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r))
import assemble as kit
from roomlib import *
import cabinet699
folder=kit.folder
assert folder.name in ('m37','m38','m39','m40','m41','m42')
baseline=r/'m36';load=lambda p:json.loads(p.read_bytes())
presses=load(baseline/'yuhang_westrow_v1.json')['drawers']
names=[n for group in presses for n in group['parts']]
old=kit.hatch_in
def track(ob):
 attr=ob.data.attributes.new('杉板合纹','FLOAT_VECTOR','POINT')
 for i,v in enumerate(ob.data.vertices):attr.data[i].vector=ob.matrix_world@v.co-BASE
def timber(m):
 o=m.copy();o.name='逍 · 匹配杉木原坯'
 graph=o.node_tree
 node=graph.nodes.new('ShaderNodeAttribute');node.attribute_name='杉板合纹';node.location=(-1412,251)
 for n in list(graph.nodes):
  if n.type=='TEX_COORD':
   for wire in list(n.outputs['Object'].links):
    target=wire.to_socket;graph.links.remove(wire);graph.links.new(node.outputs['Vector'],target)
  if n.type=='OBJECT_INFO':
   for wire in list(n.outputs['Random'].links):
    target=wire.to_socket;graph.links.remove(wire);target.default_value=.62
 return o
def module():
 assert not (folder/'bed_module689.blend').exists()
 for nm in ('pins.json','store_module689.blend','store_pins.json','selection.json','variants.json'):
  shutil.copyfile(baseline/nm,folder/nm)
 bpy.ops.wm.open_mainfile(filepath=str(baseline/'bed_module689.blend'),use_scripts=False)
 s=bpy.context.scene
 # Loose fittings reside in the same module. Each instance appends just this collection,
 # so the original handles and three trays are actually editable in the main .blend.
 holder=bpy.data.collections.new('逍遥卧房 · 活动柜件原件');s.collection.children.link(holder)
 for name in names:
  q=s.objects[name]
  assert not q.library and not q.parent
  for c in list(q.users_collection):c.objects.unlink(q)
  holder.objects.link(q)
 used=None;records=[]
 for o in list(s.objects):
  if o.name.split('.')[0]!='卧 · 杉木地板':continue
  mx=o.matrix_world
  loc=mx.translation-BASE
  if not 5.21<loc.y<6.19:continue
  if used is None:used=timber(o.data.materials[0])
  # Extend each fixed end as a 6.06-mm lip over the timber rebate.
  changed=0
  for v in o.data.vertices:
   u=mx@v.co-BASE
   for edge,tip in [(2.298,2.30406),(3.202,3.19594)]:
    if abs(u.x-edge)<.00015:
     v.co.x+=tip-edge;changed+=1
  assert changed==4,(o.name,changed,loc)
  o.data.update()
  for mod in o.modifiers:
   if mod.type=='BEVEL':mod.width=.00038
  o.data.materials[0]=used
  track(o);records.append([o.name,round(loc.y,5)])
 assert len(records)==10,records
 mod=folder/'bed_module689.blend';kit.savefile(mod)
 save(folder/'continuous_grain.json',dict(module=digest(mod),prior=digest(baseline/'bed_module689.blend'),rows=records,channel='杉板合纹',gap=.00044,course=.1946,source=digest(Path(__file__))))
 print('MATCHED',len(records),flush=True)
def shifted(s):
 R,h=old(s)
 l=next(q for q in bpy.data.materials if q.name=='逍 · 匹配杉木原坯')
 bpy.context.view_layer.update()
 mx=h.matrix_world
 wood=[i for i,q in enumerate(h.data.materials)if '地'in q.name]
 assert len(wood)>=3, [q.name for q in h.data.materials]
 for i in wood:h.data.materials[i]=l
 ids={j for q in h.data.polygons if q.material_index in wood for j in q.vertices}
 assert len(ids)==40,len(ids)
 for j in ids:
  v=h.data.vertices[j];y=(mx@v.co-BASE).y
  centre=5.3+.2*round((y-5.3)/.2)
  v.co.y+=centre+math.copysign(.0973,y-centre)-y
 for mod in h.modifiers:
  if mod.type=='BEVEL':mod.width=.00038
 h.data.update();track(h)
 # Restore the transfer collection as local objects with the same labels and cap centres.
 file=folder/'bed_module689.blend'
 with bpy.data.libraries.load(str(file),link=False,relative=True) as (a,b):
  assert all(n in a.objects for n in names);b.objects=names.copy()
 bank=bpy.data.collections.new('卧房 · 可动三屉柜')
 R.root.children.link(bank)
 for ob in b.objects:
  assert ob and ob.name in names and not ob.library,(ob and ob.name)
  bank.objects.link(ob)
  for i,matl in enumerate(ob.data.materials):
   if not matl.library:
    label=matl.name.split('.')[0]
    same=next((m for m in bpy.data.materials if m.library and m.name==label and m.library.filepath.endswith('bed_module689.blend')),None)
    if same:ob.data.materials[i]=same
 bpy.context.view_layer.update()
 controls,_,_,_=cabinet699.shape(s,BASE,presses,bank)
 assert len(controls)==3
 s['三屉柜']='在卧房 · 可动三屉柜中选择上、中或下屉空物体，按 G X 向外拉。限位为25厘米。'
 from illuminate699 import tune
 tune(s)
 return R,h
kit.hatch_in=shifted
print('START REVISION',folder.name,flush=True)
if '--pairs' not in sys.argv:module()
for key in ('yuhang','yuhang_after'):
 if (folder/(key+'_689.blend')).exists():continue
 kit.consolidate(key,load(folder/'pins.json'),folder/'bed_module689.blend')

