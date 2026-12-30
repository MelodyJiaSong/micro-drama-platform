import sys
sys.dont_write_bytecode=True
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
fp=Path(bpy.data.filepath)
out=Path(sys.argv[-1])
kit=json.loads((out.parents[1]/'kits/v2'/f'{fp.stem}_clearwell.json').read_bytes())
l=json.loads(Path(kit['layout']['path']).read_bytes())
t=json.loads(Path(kit['technical']['path']).read_bytes())
s=bpy.context.scene
D=bpy.data
def vec(v):return [round(float(z),5) for z in v]
def bound(o):
    pt=[o.matrix_world@Vector(x) for x in o.bound_box]
    return [vec(i(p) for p in zip(*pt)) for i in [min,max]]
res={'sha':hashlib.sha256(fp.read_bytes()).hexdigest(),'version':bpy.app.version_string,'source':fp.name,'scene':s.name,'objects':len(s.objects),'units':[s.unit_settings.system,s.unit_settings.scale_length],'libraries':[j.filepath for j in D.libraries],'missing':[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if p and not Path(p).exists()],'collections':{c.name:[len(c.objects),c.hide_viewport,c.hide_render] for c in D.collections if any(n in c.name for n in ('清泉','替身','借药','池','临时'))},'anchors':{},'cameras':{},'objectsLocal':{},'materials':{},'lights':{},'stand':{},'cast':{},'gates':{}}
for key,v in l['clearwell']['anchors'].items():
    ob=D.objects.get(v[0]); res['anchors'][key]=[ob.name,vec(ob.matrix_world.translation),bound(ob),list(ob.data.materials.keys())] if ob else None
for key in ['东廊去清泉室','清泉室入侧室']:
    ob=[D.objects[z] for z in t['opening'][key]['edges']]
    bb=[bound(o) for o in ob];bb.sort(key=lambda b:b[0][0])
    res['gates'][key]=[[(o.name,bound(o)) for o in ob],round(bb[2][0][0]-bb[0][1][0],5),round(bb[1][0][2],5)]
for ob in s.objects:
    x,y,z=ob.matrix_world.translation
    if -0.5<x<11 and 21<y<33.5:
        if ob.type=='LIGHT': res['lights'][ob.name]=[vec(ob.location),ob.data.type,ob.data.energy,vec(ob.data.color)]
        if ob.type=='MESH':
            b=bound(ob)
            if b[0][2]<2.7 and b[1][2]>-0.05:
                res['objectsLocal'][ob.name]=[b,[q.name for q in ob.users_collection],list(ob.data.materials.keys())]
                for mat in ob.data.materials:
                    if mat and mat.name not in res['materials'] and mat.node_tree:
                        res['materials'][mat.name]=[Counter(n.type for n in mat.node_tree.nodes),[(n.name, [(i.name,'node' if i.is_linked else round(i.default_value,4)) for i in n.inputs if i.name in ('Roughness','Metallic','IOR','Transmission Weight')]) for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED']]
people=[p for p in t['cast']['people'] if p['area']=='clearwell']
for p in people:
    inst=[(k,v[0]) for k,v in res['objectsLocal'].items() if p['colour'] in v[2] and abs(v[0][0][0]-p['origin'][0])<1 and abs(v[0][0][1]-p['origin'][1])<1]
    res['cast'][p['colour']]=[p['origin'],len(inst),[min(v[0][2] for k,v in inst),max(v[1][2] for k,v in inst)] if inst else None,inst]
dg=bpy.context.evaluated_depsgraph_get()
from mathutils.bvhtree import BVHTree
verts=[]; faces=[];names=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render or not o.visible_get() or any('替身' in c.name for c in o.users_collection) or any('替身' in z for z in o.data.materials.keys()):continue
    bb=bound(o)
    if any(bb[1][i]<m or bb[0][i]>n for i,(m,n) in enumerate([(-1,11),(19.5,33.5),(-.2,3.5)])):continue
    e=o.evaluated_get(dg);base=len(verts)
    verts.extend(e.matrix_world@v.co for v in e.data.vertices)
    faces.extend([base+j for j in f.vertices] for f in e.data.polygons)
    names.extend([o.name]*len(e.data.polygons))
bvh=BVHTree.FromPolygons(verts,faces)
res['bvh']=[len(verts),len(faces),len(set(names))]
def ray(a,b):
    delta=Vector(b)-Vector(a)
    h=bvh.ray_cast(Vector(a),delta.normalized(),delta.length)
    return [names[h[2]],vec(h[0])] if h[0] is not None else None
for c in kit['cameras']:
    for name,v in l[c]['views'].items():
        cam=D.objects[v['camera']]
        unit=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
        dev=unit.angle(Vector(v['target'])-cam.matrix_world.translation)
        res['cameras'][cam.name]=[vec(cam.matrix_world.translation),cam.data.type,round(cam.data.lens,4),round(cam.data.sensor_width,4),round(cam.data.clip_start,4),round(dev,6),ray(cam.matrix_world.translation,v['target']),[[vec(world_to_camera_view(s,cam,Vector(p['joints']['眉心']))),ray(cam.matrix_world.translation,p['joints']['眉心'])] for p in people]]
for x,y,z in [(4.276,31.241,.215),(6.599,29.378,0),(1.68,26.32,0),(5.6,21.28,0),(4.284,28.19,0),(2.0,30,0),(4.284,31.871,0),(5.6,25,0),(1.69,25.5,0),(4.284,30.07,0)]:
    hits=[]
    for h in [.31,.92,1.5,1.79]:
        for k in range(32):
            ang=math.pi*k/16
            hit=ray((x,y,z+h),(x+.32*math.cos(ang),y+.32*math.sin(ang),z+h))
            if hit:hits.append(hit[0])
    res['stand'][str((x,y,z))]=[ray((x,y,z+.33),(x,y,-.12)),ray((x,y,z+.4),(x,y,z+1.87)),Counter(hits)]
res['walking']={}
res['reach']={}
for k,v in res['objectsLocal'].items():
    if any(n in k for n in ('药瓶','接戏','药板','搁板','药瓷')) and v[0][0][1]>31:
        xx=sum(b[0] for b in v[0])/2;yy=sum(b[1] for b in v[0])/2; zz=sum(b[2] for b in v[0])/2
        res['reach'][k]=[v[0],ray((xx,31.69,.38),(xx,31.69,-.1)),ray((xx,31.69,1.35),(xx,yy,zz))]
for name,line in {'east':[(5.6,20.91),(5.6,27.7),(6.62,27.7),(6.62,29.38)],'vow':[(6.62,28.1),(1.68,28.1),(1.68,25.52)],'west':[(1.68,28.1),(1.68,31.7)],'north':[(4.284,31.24),(4.284,31.85)]}.items():
    n=0; hits=[]; support=[]
    for (x,y),(u,v) in zip(line,line[1:]):
        m=math.ceil(math.hypot(u-x,v-y)/.083)
        for j in range(m+1):
            X,Y=x+(u-x)*j/m,y+(v-y)*j/m
            r=ray((X,Y,.32),(X,Y,-.2))
            support.append(r[1][2] if r else None)
            n+=1
            for z in [.31,1.02,1.72]:
                for dx,dy in [(.3,0),(-.3,0),(0,.3),(0,-.3)]:
                    f=ray((X,Y,z),(X+dx,Y+dy,z))
                    if f:hits.append(f[0])
    res['walking'][name]=[line,n,Counter(hits),support]
(out/'blender.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
print('VERIFIED',fp.name,res['sha'],res['version'],res['scene'],len(res['objectsLocal']))

