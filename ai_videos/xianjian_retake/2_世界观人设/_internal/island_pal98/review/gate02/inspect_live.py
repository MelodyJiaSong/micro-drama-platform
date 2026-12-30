import bpy,sys,collections,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
objs=list(s.objects)
p=Path(sys.argv[-1])
def v(x):return tuple(round(float(t),4)for t in x)
def bounds(o):
 if o.type in {'MESH','CURVE','FONT','SURFACE'}:
  pts=[o.matrix_world@Vector(w)for w in o.bound_box]
  return [v(min(pt[i]for pt in pts)for i in range(3)),v(max(pt[i]for pt in pts)for i in range(3))]
def info(o):
 return [o.name,o.type,[c.name for c in o.users_collection],v(o.matrix_world.translation),bounds(o),o.hide_render,[a.name for a in getattr(o.data,'materials',[]) if a],getattr(o.data,'lens',None),getattr(o.data,'body','')if o.type=='FONT'else'']
d={'file':bpy.data.filepath,'version':bpy.app.version_string,'units':[s.unit_settings.system,s.unit_settings.scale_length],'engine':s.render.engine,'library':[l.filepath for l in bpy.data.libraries],'images':[(i.name,bool(i.packed_file),i.source)for i in bpy.data.images],'count':dict(collections.Counter(o.type for o in objs)),'collections':{c.name:len(c.objects)for c in bpy.data.collections},'materials':{m.name:dict(collections.Counter(z.type for z in m.node_tree.nodes))if m.node_tree else {}for m in bpy.data.materials},'objects':[info(o)for o in objs],'actions':[a.name for a in bpy.data.actions],'frames':(s.frame_start,s.frame_end),'lights':[(a.name,a.type,a.energy)for a in bpy.data.lights]}
(p/'inspection_live.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
print("CHECK",d['version'],d['file'],d['count'],d['units'],len(d['materials']),len(d['images']))