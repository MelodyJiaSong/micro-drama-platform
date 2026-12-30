import bpy, sys, json, math, hashlib, time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
assert here.parent.name=="review" and here.name in ("vow01","wedding01")
filepath=Path(bpy.data.filepath)
k=json.loads((here/"input_check.json").read_bytes())
expected=k['rows'][1]
assert filepath.resolve()==Path(expected["path"]).resolve()
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,'sha256').hexdigest()
digest=sha(filepath)
assert digest==expected['sha256']
sc=bpy.context.scene
assert sc.name==filepath.stem
deps=bpy.context.evaluated_depsgraph_get()
def v3(v):return [round(float(x),6) for x in v]
def bbox(o):
    pts=[o.matrix_world@Vector(p) for p in o.bound_box]
    return [v3(map(min,zip(*pts))),v3(map(max,zip(*pts)))]
def matnames(obj):return [m.name for m in obj.material_slots]
def near(bb):
    a,b=bb
    return all(b[i]>v for i,v in enumerate((-3.7,21,-.4))) and all(a[i]<v for i,v in enumerate((3.7,27.9,4.8)))
def props(o):return {k:str(o[k])[:235] for k in o.keys() if k!='_RNA_UI'}
def col(o):return [c.name for c in o.users_collection]
def filedep():
    return [dict(name=i.name,source=i.source,path=i.filepath,packed=bool(i.packed_file),exists=Path(bpy.path.abspath(i.filepath)).is_file(),size=list(i.size)) for i in bpy.data.images if i.source in ('FILE','TILED','SEQUENCE','MOVIE')]
cams,sets,lights,mats={},{},{},set()
allkeys=Counter()
allcols=Counter()
for obj in sc.objects:
    typ=obj.type
    if typ=='CAMERA':
        if 'vow' in obj.name or obj.name.startswith('wedding_') or '榻' in obj.name:
            c=obj.data
            cams[obj.name]=dict(eye=v3(obj.matrix_world.translation),forward=v3(-obj.matrix_world.col[2].xyz),lens=c.lens,near=c.clip_start,far=c.clip_end,span=c.ortho_scale if c.type=='ORTHO' else None,projection=c.type,shift=[c.shift_x,c.shift_y],sensor=c.sensor_width,props=props(obj))
    if typ=='LIGHT':
        pos=obj.matrix_world.translation
        if -7<pos.x<8 and 17<pos.y<32 or obj.data.type=='SUN':
            lights[obj.name]=dict(energy=obj.data.energy,color=v3(obj.data.color),type=obj.data.type,loc=v3(pos),hidden=obj.hide_render,props=props(obj))
    if typ not in ('MESH','CURVE','SURFACE','FONT','EMPTY'): continue
    bb=bbox(obj)
    if not near(bb) and 'vow' not in str(props(obj)) and 'recline' not in str(props(obj)):continue
    allkeys.update(obj.keys())
    allcols.update(col(obj))
    e=obj.evaluated_get(deps)
    sets[obj.name]=dict(type=typ,at=v3(obj.matrix_world.translation),bounds=bbox(e),collections=col(obj),render=not obj.hide_render,viewport=not obj.hide_viewport,visible=obj.visible_get(),props=props(obj),materials=matnames(obj),modifiers=[m.type for m in obj.modifiers],faces=len(e.data.polygons) if typ=='MESH' else None)
    mats.update(matnames(obj))
def value(inp):
    if inp.is_linked:return '@'+inp.links[0].from_node.name+'.'+inp.links[0].from_socket.name
    v=getattr(inp,'default_value',None)
    if isinstance(v,(str,int,float,bool)) or v is None:return v
    try:return v3(v)
    except Exception:return str(v)
def texture(mat):
    if not mat.node_tree:return {'diffuse':v3(mat.diffuse_color)}
    return {n.name:{'type':n.type,'inputs':{i.name:value(i) for i in n.inputs if i.enabled and (i.is_linked or i.name in ('Scale','Detail','Roughness','Strength','Distance','Color','Base Color','Metallic','IOR','Emission Color','Emission Strength','Vector','Normal'))},'mode':getattr(n,'operation',None),'ramp':[[p.position,v3(p.color)] for p in n.color_ramp.elements] if n.type=='VALTORGB' else None} for n in mat.node_tree.nodes}
unit=sc.unit_settings
output=dict(blender=bpy.app.version_string,project=expected['path'],sha256=digest,scene=sc.name,properties=props(sc),sceneCount=len(bpy.data.scenes),unit=unit.system,scale=unit.scale_length,threads=sc.render.threads,objectCount=len(sc.objects),meshCount=sum(o.type=='MESH' for o in sc.objects),cameraCount=sum(o.type=='CAMERA' for o in sc.objects),camera=cams,render=[sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.view_settings.gamma],libraries=[ll.filepath for ll in bpy.data.libraries],missing=[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if p and not Path(p).exists()],textures=filedep(),lights=lights,collections=allcols,keys=allkeys,objects=sets,materials={n:texture(bpy.data.materials[n]) for n in sorted(mats) if n in bpy.data.materials})
with (here/'blender_read.json').open('x',encoding='utf-8') as f:json.dump(output,f,ensure_ascii=False,indent=1)
print('READ OK',filepath.name,len(sets),len(mats),len(cams),flush=True)
