from pathlib import Path
import bpy, sys, hashlib, json, re, array
from mathutils import Vector
W=Path(__file__).resolve().parent
B=W.parents[1]
def sha(path):
 with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def v(a):return [round(x,6) for x in a]
def arg(a):
 if hasattr(a,'__len__') and not isinstance(a,str):return v(a)
 if isinstance(a,float):return round(a,7)
 return a
def shader(tree):
 if not tree:return None
 return {n.name:[n.type, {p.identifier:([p.links[0].from_node.name,p.links[0].from_socket.identifier] if p.is_linked else arg(p.default_value)) for p in n.inputs if p.is_linked or (hasattr(p,'default_value') and p.type in ('VALUE','BOOLEAN','VECTOR','RGBA','INT','STRING'))},n.image.name if hasattr(n,'image') and n.image else None,[[e.position,v(e.color)] for e in n.color_ramp.elements] if hasattr(n,'color_ramp') else None] for n in tree.nodes}
def mesh(d):
 h=hashlib.sha256()
 for attr,field,n,typ in [('vertices','co',3,'f'),('loops','vertex_index',1,'i'),('polygons','material_index',1,'i')]:
  vals=getattr(d,attr); a=array.array(typ,[0])*(n*len(vals));vals.foreach_get(field,a); h.update(a)
 return h.hexdigest()
for version in ['m50','m46']:
 for tag in ('yuhang','yuhang_after'):
  src=B/version/(tag+'_689.blend')
  if not src.exists(): continue
  output=W/(version+'_'+tag+'.json')
  if output.exists(): continue
  fp=sha(src);print('OPEN',src,fp,flush=True)
  bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
  s=bpy.context.scene
  print('SCENE',s.name,len(s.objects),flush=True)
  mats=set(); objects={}; cameras={}; lights={}; meshes={}
  for o in s.objects:
   if o.type=='LIGHT':
    lights[o.name]=[o.data.type,v(o.matrix_world.translation),v(o.matrix_world.to_quaternion()@Vector((0,0,-1))),o.data.energy,v(o.data.color),o.hide_render]
   if o.type=='CAMERA':
    if 'inn' in o.name or 'court' in o.name or 'street' in o.name:
     cameras[o.name]=dict(eye=v(o.matrix_world.translation),axis=v(o.matrix_world.to_quaternion()@Vector((0,0,-1))),type=o.data.type,lens=o.data.lens,sensor=o.data.sensor_width,span=o.data.ortho_scale,shift=[o.data.shift_x,o.data.shift_y])
    continue
   corners=[o.matrix_world@Vector(pt)for pt in o.bound_box]
   lo=v(map(min,zip(*corners))); hi=v(map(max,zip(*corners)))
   if hi[1]<-41 or lo[1]>-11.8 or lo[0]>23 or hi[0]<-23:continue
   mt=[p.name for p in o.material_slots];mats.update(mt);mh=None
   if o.type=='MESH':
    key=o.data.as_pointer()
    if key not in meshes:meshes[key]=mesh(o.data)
    mh=meshes[key]
   objects[o.name]=[lo,hi,v(o.matrix_world.translation),v(o.matrix_world.to_euler()),mt,mh,o.hide_render,o.parent.name if o.parent else None,[c.name for c in o.users_collection],o.type,[[m.type,m.show_render]for m in o.modifiers]]
  out=dict(file=src.as_posix(),sha256=fp,layout=sha(B/version/(tag+'_layout.json')),version=bpy.app.version_string,unit=s.unit_settings.system,scale=s.unit_settings.scale_length,total=len(s.objects),settings=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],objects=objects,cameras=cameras,lights=lights,world=shader(s.world.node_tree),materials={a.name:shader(a.node_tree) for a in bpy.data.materials if a.name in mats},libraries={lib.name:(hashlib.sha256(lib.packed_file.data).hexdigest() if lib.packed_file else None) for lib in bpy.data.libraries})
  assert sha(src)==fp
  output.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
  print('SAVED MEASUREMENTS',output,len(objects),len(meshes),flush=True)
