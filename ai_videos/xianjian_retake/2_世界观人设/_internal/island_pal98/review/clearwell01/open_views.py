import bpy, sys, os, hashlib, json, math, re, time
from pathlib import Path
from mathutils import Vector
from collections import Counter
from bpy_extras.object_utils import world_to_camera_view
folder=Path(os.environ['TRIAL_BASE']).resolve()
assert folder.name in ('clearwell01','cutwell01')
root=folder.parents[1]
project=Path(bpy.data.filepath).resolve()
kit=json.loads((root/'kits'/'v2'/('shuiyue_cut_clearwell.json' if folder.name=='cutwell01' else 'shuiyue_clearwell.json')).read_bytes())
assert project==Path(kit['project']['path']).resolve()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        while part:=stream.read(1048576):h.update(part)
    return h.hexdigest()
def save(n,x):
    (folder/n).write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def xyz(v):return [round(float(i),6) for i in v]
def getbounds(o):
    points=[o.matrix_world@Vector(b) for b in o.bound_box]
    return [xyz(fn(p[i] for p in points) for i in range(3)) for fn in (min,max)]
hash0=sha(project)
assert hash0==kit['project']['sha256']
assert bpy.app.version[:2]==(5,2)
scene=bpy.context.scene
layout=json.loads(Path(kit["layout"]["path"]).read_bytes())
cams={v['camera']:v for title in kit['cameras'] for v in layout[title]['views'].values()}
for name in kit['details']:cams.setdefault(name.lstrip('+'),{})
print('START',folder.name,bpy.app.version_string,scene.name,hash0,len(scene.objects),scene.render.threads,flush=True)
start=scene.camera
data=dict(version=bpy.app.version_string,filename=project.as_posix(),sha256=hash0,scene=scene.name,threads=scene.render.threads,unit=[scene.unit_settings.system,scene.unit_settings.scale_length],engine=scene.render.engine,pixels=[scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage],color=[scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma],sceneCounts=dict(Counter(o.type for o in scene.objects)),polygons=sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),external=[],images=[],libraries=[bpy.path.abspath(l.filepath) for l in bpy.data.libraries],collections={},cameras={},lamps=[],objects={},materials={},anchors={})
for i in bpy.data.images:
    if i.type=='RENDER_RESULT':continue
    external=bool(i.source in ('FILE','SEQUENCE','MOVIE','TILED') and not i.packed_file)
    path=Path(bpy.path.abspath(i.filepath))
    data['images'].append([i.name,i.source,bool(i.packed_file),i.filepath, i.packed_file.size if i.packed_file else None])
    if external:data['external'].append([i.name,str(path),path.is_file()])
for c in bpy.data.collections:
    data['collections'][c.name]=[len(c.objects),c.hide_viewport,c.hide_render]
for key in kit['cameras']:
    vals={}
    for label,v in layout[key]['anchors'].items():
        o=scene.objects.get(v[0])
        vals[label]=dict(name=v[0],expected=v[1:],origin=xyz(o.matrix_world.translation) if o else None,bounds=getbounds(o) if o else None,delta=round((o.matrix_world.translation-Vector(v[1:])).length,7) if o else None)
    data['anchors'][key]=vals
materials=set()
for o in scene.objects:
    if o.type=='LIGHT':
        data['lamps'].append([o.name,xyz(o.matrix_world.translation),o.data.type,o.data.energy,xyz(o.data.color),o.hide_render])
    if o.type not in {'MESH','CURVE','SURFACE','FONT','EMPTY'}:continue
    lim=getbounds(o)
    if lim[0][0]>11 or lim[1][0]<-0.8 or lim[0][1]>33.5 or lim[1][1]<20.5 or lim[0][2]>6.0:continue
    ms=[m.material.name for m in o.material_slots if m.material]
    materials.update(ms)
    data['objects'][o.name]=dict(type=o.type,b=lim,p=xyz(o.matrix_world.translation),coll=[c.name for c in o.users_collection],render=not o.hide_render,visible=o.visible_get(),m=ms,parent=o.parent.name if o.parent else None,mod=[m.type for m in o.modifiers])
for n in sorted(materials):
    m=bpy.data.materials[n];nodes=[]
    if m.node_tree:
        for node in m.node_tree.nodes:
            nd=dict(type=node.type)
            if node.type=='TEX_IMAGE':nd.update(texture=node.image.name if node.image else None)
            if node.type in ('BSDF_PRINCIPLED','BUMP','MAPPING','NORMAL_MAP','TEX_NOISE','BSDF_GLASS'):
                nd['sockets']={i.name:([l.from_node.type for l in i.links] if i.is_linked else (xyz(i.default_value) if hasattr(i.default_value,'__len__') else round(i.default_value,5))) for i in node.inputs if hasattr(i,'default_value') and i.name in ('Base Color','Roughness','Metallic','Normal','Transmission Weight','Strength','Distance','Scale','Detail','IOR','Alpha')}
            nodes.append(nd)
    data['materials'][n]=nodes
save('geometry.json',data)
deps=bpy.context.evaluated_depsgraph_get()
aims={k:v['origin'] for k,v in data['anchors']['clearwell'].items() if v['origin']}
for name,cam in cams.items():
    obj=scene.objects.get(name)
    if not obj or obj.type!='CAMERA':
        data['cameras'][name]={'error':'absent'};continue
    scene.camera=obj
    eye=obj.matrix_world.translation.copy();rot=obj.matrix_world.to_quaternion()
    look=rot@Vector((0,0,-1))
    lens=obj.data
    corners=lens.view_frame(scene=scene)
    pts={}
    for key,pt in aims.items():
        v=world_to_camera_view(scene,obj,Vector(pt))
        pts[key]=xyz(v)
    grid=[]
    for j in range(9):
        line=[]
        for i in range(15):
            u=(i+.5)/15;v=(j+.5)/9
            vec=corners[1].lerp(corners[2],1-u).lerp(corners[0].lerp(corners[3],1-u),1-v)
            if lens.type=='ORTHO':
                src=eye+rot@Vector((vec.x,vec.y,-lens.clip_start));direction=look
            else:
                direction=rot@vec.normalized()
                src=eye+direction*(lens.clip_start*abs(vec.length/vec.z))
            hit,loc,n,index,hitobj,m=scene.ray_cast(deps,src,direction,distance=min(60,lens.clip_end))
            line.append([hitobj.name,round((loc-src).length,4)] if hit else None)
        grid.append(line)
    data['cameras'][name]=dict(eye=xyz(eye),look=xyz(look),type=lens.type,lens=lens.lens,clip=[lens.clip_start,lens.clip_end],span=lens.ortho_scale,sensor=lens.sensor_width,shift=[lens.shift_x,lens.shift_y],anchors=pts,rayGrid=grid,center=grid[4][7],eyeError=(eye-Vector(cam['eye'])).length if cam else None,aimError=round(look.angle((Vector(cam['target'])-eye).normalized(),0),6) if cam else None)
    print('view',name,xyz(eye),grid[4][7],flush=True)
scene.camera=start
data['afterSHA']=sha(project)
save('geometry.json',data)
print('DONE',len(data['objects']),len(data['materials']),len(data['external']),len(data['cameras']),flush=True)
