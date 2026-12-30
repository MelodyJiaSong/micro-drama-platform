import bpy as b,sys,json,hashlib,math,collections
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
file=Path(b.data.filepath)
dest=Path(sys.argv[-1])
f=(dest/'measurement.txt').open('w',encoding='utf8')
def say(*args):print(*args,file=f,flush=True)
def fmt(v):return tuple(round(x,4) for x in v)
def box(ob):
    a=[ob.matrix_world@Vector(t) for t in ob.bound_box]
    return [fmt(min(t[i]for t in a)for i in range(3)),fmt(max(t[i]for t in a)for i in range(3))]
sc=b.context.scene
obs=sc.objects
say(file,hashlib.file_digest(file.open('rb'),'sha256').hexdigest(),sc.name,sc.unit_settings.system,sc.unit_settings.scale_length,len(obs),len(b.data.libraries),[i.filepath for i in b.data.images if i.source=='FILE' and not i.packed_file])
say('groups',[(k.name,len(k.objects),k.hide_render,k.hide_viewport)for k in b.data.collections if k.objects and ('palace' in k.name or '替' in k.name or '伤' in k.name or '殿' in k.name)])
layout=json.loads(file.with_name(file.stem+'_map.json').read_bytes())
geo=json.loads(file.with_name(file.stem+'_technical.json').read_bytes())
for name,row in layout['palace']['anchors'].items():
    ob=obs.get(row[0])
    say('锚',name,ob.name,box(ob),fmt(ob.dimensions),fmt(ob.matrix_world.translation),[m.name for m in ob.data.materials], [k.name for k in ob.users_collection])
for name,entry in geo['opening'].items():
    if '廊' not in name:continue
    for q in entry['edges']:say('门',q,box(obs[q]))
for k,v in layout.items():
    if not k.startswith('palace'):continue
    for direction,cam in v['views'].items():
        if direction=='default':continue
        o=obs[cam['camera']]
        projections={}
        for name,row in layout['palace']['anchors'].items():
            p=world_to_camera_view(sc,o,Vector(row[1:]))
            if p.z>0:projections[name]=fmt((p.x,p.y))
        say('视',o.name,o.data.type,fmt(o.matrix_world.translation),round(o.data.lens,3),round(o.data.clip_start,3),projections)
say('人物',[(p['area'],p['action'],p['height'],fmt(p['origin']))for p in geo['cast']['people']if 'palace' in p['area']])
say('窗口',collections.Counter(a['wall']for a in geo['fenestration']['apertures']if a['room']=='palace'))
local=[]
with (dest/'objects.tsv').open('w',encoding='utf8')as g:
    for o in obs:
        if o.type not in ('MESH','CURVE','LIGHT','ARMATURE','EMPTY'):continue
        if not -13<o.matrix_world.translation.x<14 or not 5<o.matrix_world.translation.y<25:continue
        group=' '.join(k.name for k in o.users_collection)
        lo,hi=box(o)
        print(o.name,o.type,group,lo,hi,o.hide_render,o.hide_viewport,[m.name for m in getattr(o.data,'materials',[])],file=g,sep='\t')
        if o.type=='MESH' and not(o.hide_render or o.hide_viewport) and lo[2]<3.6 and hi[2]>-.12 and not any(a in group for a in ['替身','阻挡','人物','演员','stance','blocking','standin','cast','restage','fallen','trial']):local.append(o)
say('周围可见网格',len(local))
vertices=[];faces=[];names=[];dg=b.context.evaluated_depsgraph_get()
for o in local:
    ob=o.evaluated_get(dg)
    mesh=ob.data
    if len(mesh.vertices)>100000: say('大物件',ob.name,len(mesh.vertices))
    offset=len(vertices);m=ob.matrix_world
    vertices.extend([m@v.co for v in mesh.vertices])
    faces.extend([tuple(offset+i for i in p.vertices) for p in mesh.polygons]);names.extend([ob.name]*len(mesh.polygons))
say('BVH',len(vertices),len(faces))
tree=BVHTree.FromPolygons(vertices,faces)
def ray(p,d,l=5):
    loc,n,idx,r=tree.ray_cast(Vector(p),Vector(d),l)
    return (names[idx],fmt(loc),round(r,4)) if loc is not None else None
for x,y in [(0,8.96),(-4.48,21.28),(5.6,21.28)]:
    say('洞',x,y,[ray((x,y,1.6),d) for d in [(-1,0,0),(1,0,0),(0,0,-1),(0,0,1)]])
for x,y in [(1.5,15.4),(6.6,15.4),(-2,15.4),(-6.8,15.4),(-6.9,14.27),(-6.9,16.53)]:
    say('界',x,y,[ray((x,y,1.52),d,30)for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1)]])
for title,pts in [('南-炉前-西',[(-.24,6.2),(-.24,11.2),(-2.88,15.44),(-4.48,19.44),(-4.48,23.9)]),('东-西跨厅',[(5.83,24),(5.83,19.2),(2.02,17.91),(-2.81,17.91),(-4.48,20.04),(-4.48,23.82)]),('绕炉近供案',[(-2.94,15.42),(-4.14,14.06),(-5.62,13.23),(-6.42,13.19),(-6.28,15.4),(-6.28,17.6),(-4.42,16.34),(-2.94,15.42)]),('直穿炉负对照',[(-3,15.2),(-5.52,15.2)])]:
    samples=0;miss=0;bad=collections.Counter();zvals=[];minr=2;nearest=None
    for a,bb in zip(pts,pts[1:]):
        n=math.ceil(math.dist(a,bb)/.04)
        for i in range(n+1):
            x,y=[c+(d-c)*i/n for c,d in zip(a,bb)]
            floor=ray((x,y,.26),(0,0,-1),.65)
            samples+=1
            if not floor:miss+=1;continue
            z=floor[1][2];zvals.append(z)
            for h in [.25,.44,.62,.8,.98,1.16,1.34,1.52,1.65]:
                a0,norm,j,r=tree.find_nearest(Vector((x,y,z+h)),.62)
                if j is not None:
                    if r<minr:minr=r;nearest=(names[j],fmt((x,y,z+h)))
                    if r<.218:bad[names[j]]+=1
    say('实走',title,pts,samples,miss,round(min(zvals),4),round(max(zvals),4),round(minr,4),nearest,bad.most_common(12))
for key,pt in [('转身',(-2.72,15.49)),('跪坐前',(-6.34,14.27)),('侧门',(5.6,21.28)),('援助',(1.73,20))]:
    x,y=pt
    say(key,pt,'最小横空',min((ray((x,y,z),(math.sin(i*math.pi/36),math.cos(i*math.pi/36),0),3) or ('',(),3))[2]for i in range(72)for z in [.29,.55,.83,1.12,1.45,1.7]))
say('END')
f.close()