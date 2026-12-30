"""实测材质、灯光和外院造景的工程位置。"""
from pathlib import Path
import sys,bpy,json,collections
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from finish729 import tag,centre,root
from mathutils import Vector as V
from evidence698 import sha
v,k=sys.argv[sys.argv.index('--')+1:];m=R/v;file=m/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene;bpy.context.view_layer.update()
def rnd(a):return [round(float(q),5)for q in a]
def dump(o):
 p=[o.matrix_world@V(i)for i in o.bound_box]
 data=dict(type=o.type,zone=[c.name for c in o.users_collection],name=o.name,t=tag(o),a=rnd([min(i[j]for i in p)for j in range(3)]),b=rnd([max(i[j]for i in p)for j in range(3)]),pos=rnd(o.location),mats=[m.name for m in o.data.materials if m]if hasattr(o.data,'materials')else [],faces=len(o.data.polygons)if o.type=='MESH'else 0,mods=[a.type for a in o.modifiers],parent=o.parent.name if o.parent else None,hidden=o.hide_render,vis=o.visible_camera)
 if o.type=='LIGHT':data['light']=[o.data.type,o.data.energy,rnd(o.data.color)]
 return data
obs=[dump(o)for o in s.objects if o.type in ('MESH','CURVE','SURFACE','LIGHT','FONT','CAMERA')]
mats={}
for a in s.objects:
 if not hasattr(a.data,'materials'):continue
 for mt in a.data.materials:
  if not mt or mt.name in mats:continue
  sh=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)if mt.node_tree else None
  if not sh:continue
  def val(j):
   q=sh.inputs[j]
   if q.is_linked:return q.links[0].from_node.name
   return rnd(q.default_value) if not isinstance(q.default_value,float)else q.default_value
  mats[mt.name]=dict(used=mt.users,params={j:val(j)for j in ['Base Color','Roughness','Metallic','Normal','Transmission Weight','Emission Strength','Alpha','Specular IOR Level']},nodes=len(mt.node_tree.nodes))
data=dict(sha=sha(file),obs=obs,mats=mats,world=[(n.name,n.type)for n in s.world.node_tree.nodes],settings=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma])
out=m/(k+'_surfaces.json')
out.write_text(json.dumps(data,ensure_ascii=False),'utf8')
print('DUMPED',len(obs),len(mats),flush=True)

