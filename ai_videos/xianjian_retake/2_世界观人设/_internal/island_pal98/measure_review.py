"""可供审查员在自己的上下文调用的原始读数。只读送审件，不写判断或签名。"""
from pathlib import Path
from hashlib import sha256
import sys,os,json,math,bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
here=Path(__file__).resolve().parent
def grab(p):return json.loads(Path(p).read_bytes())
def digest(path):
    h=sha256()
    with open(path,'rb')as f:
        for it in iter(lambda:f.read(1<<20),b''):h.update(it)
    return h.hexdigest()
def rounded(x):return [round(w,5) for w in x]
def run(key,kit):
    dest=(here/'review'/key).resolve()
    assert dest.parent==here/'review'
    ticket=grab(dest/'journal.json')
    assert ticket['baseline']==digest(dest/'baseline.md') and len(ticket['routes'])==2
    k=grab(here/'kits/v2'/(kit+'.json'))
    assert ticket['identity']==k['space']
    p=Path(k['project']['path']).resolve()
    assert p.is_relative_to(here)and k['project']['sha256']==digest(p)
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    monitors={};angles={};meta={}
    for rec in k['cameras'].values():
        for v,ref in rec['comparisons'].items():
            meta[ref['path']]=v
    for key2,ref in k['details'].items():meta[ref['path']]=key2
    for photo,view in meta.items():
        record=grab(Path(photo).with_suffix('.json'))
        name=record['camera'];cam=s.objects[name]
        ref=cam.matrix_world
        angles[name]=dict(view=view,mode=record['mode'],eye=rounded(ref.translation),forward=rounded(ref.to_quaternion()@Vector((0,0,-1))),focal=cam.data.lens,scale=cam.data.ortho_scale,clip=[cam.data.clip_start,cam.data.clip_end],type=cam.data.type,bound=record['project']==k['project']['sha256']and digest(photo)==record['image'])
    parts={};lights={};counts={};mats={}
    for o in s.objects:
        if o.type=='LIGHT':
            lights[o.name]=[o.data.type,o.data.energy,rounded(o.location),rounded(o.data.color)]
            continue
        if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
        tag=o.get('part','');count=counts.setdefault(tag,{})
        stem=o.name.split('.')[0];count[stem]=count.get(stem,0)+1
        pos=o.matrix_world.translation
        corners=[o.matrix_world@Vector(v)for v in o.bound_box]
        b=list(zip(*corners))
        r=parts.setdefault(tag,{})
        r[o.name]=dict(pos=rounded(pos),lo=rounded(map(min,b)),hi=rounded(map(max,b)),dims=rounded(o.dimensions),label=o.get('layout_ref'),mat=[m.material.name for m in o.material_slots if m.material],mesh=o.data.name,faces=len(o.data.polygons)if o.type=='MESH'else None,hidden=o.hide_render or all(c.hide_render for c in o.users_collection),groups=[c.name for c in o.users_collection])
        if tag.startswith('blocking.') and (stem.startswith(('头','左足','右足','左掌','右掌','胯部')) or '足'in stem):
            center=sum(corners,Vector())/8
            monitors[o.name]=dict(part=tag,center=rounded(center),projection={n:rounded(world_to_camera_view(s,s.objects[n],center)) for n in angles})
    for mat in bpy.data.materials:
        if not mat.users:continue
        mats[mat.name]=dict(source=mat.get('扫描'),width=mat.get('单幅米'),rough=mat.roughness,nodes=[q.type for q in mat.node_tree.nodes]if mat.node_tree else[])
    out=dict(file=k['project'],version=bpy.app.version_string,scene=s.name,tag=s.get('实例'),revision=s.get('编号'),scale=s.unit_settings.scale_length,objects=len(s.objects),parts=parts,counts=counts,actors=monitors,cameras=angles,materials=mats,lights=lights,libraries=[l.filepath for l in bpy.data.libraries],external=[q.filepath for q in bpy.data.images if not q.packed_file and q.source in ('FILE','TILED') and q.users])
    path=dest/'opened_meters.json'
    with path.open('x',encoding='utf8')as f:json.dump(out,f,ensure_ascii=False,separators=(',',':'))
    print(path,s.name,s.get('编号'),len(angles),len(s.objects),len(mats),len(out['external']),flush=True)
if __name__=='__main__':
    for req in sys.argv[sys.argv.index('--')+1:]:run(*req.split(':'))
