"""从发行工程的求值网格逐孔量测，固定窗仅作视觉通路。"""
import sys,bpy,math,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spatial import *
from edition import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def run():
    obj=master('temple')
    bpy.ops.wm.open_mainfile(filepath=str(obj),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    scene.frame_set(1);bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    verts=[];faces=[];names=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:continue
        assert o.get('功能')!='test'
        ob=o.evaluated_get(deps)
        M=ob.matrix_world
        pts=[M@Vector(co)for co in ob.bound_box]
        if min(p.y for p in pts)>.355 or max(p.y for p in pts)<-.355 or max(p.z for p in pts)<-.05 or min(p.z for p in pts)>2.8 or min(p.x for p in pts)>4.49 or max(p.x for p in pts)<-4.49:continue
        mesh=ob.to_mesh()
        # 仅取立面附近多边形，保留雕边与固有的孔洞。
        for f in mesh.polygons:
            co=[M@mesh.vertices[i].co for i in f.vertices]
            if min(p.y for p in co)>.355 or max(p.y for p in co)<-.355:continue
            if min(p.x for p in co)>4.49 or max(p.x for p in co)<-4.49:continue
            faces.append(tuple(range(len(verts),len(verts)+len(co))))
            verts.extend(co);names.append(o.name)
        ob.to_mesh_clear()
    bv=BVHTree.FromPolygons(verts,faces)
    def ray(p,v,size):
        hit=bv.ray_cast(p,v,size)
        return [list(hit[0]),names[hit[2]],hit[3]] if hit[0]is not None else None
    def through(x,z):
        return ray((x,-.348,z),(0,1,0),.695)
    probes={};bad=[]
    for p in [-.011,.0,.047]:
        readings={}
        for lab,origin,direction in [('西',(0,p,1.23),(-1,0,0)),('东',(0,p,1.23),(1,0,0)),('下',(0,p,1.23),(0,0,-1)),('上',(0,p,1.23),(0,0,1))]:
            readings[lab]=ray(origin,direction,2.1)
        probes[str(p)]=readings
    for x in np.linspace(-.935,.935,45):
        for z in np.linspace(.012,2.312,56):
            hit=through(x,z)
            if hit:bad.append([float(x),float(z),hit])
    panels=[]
    for side in [-1,1]:
        for j in range(3):
            center=side*(2.012+(.5+j)*.782)
            apertures=[]
            for a in range(6):
                x=center+(a-2.5)*.084
                for z in [1.18,1.31,1.48,1.67,1.86,2.04,2.18,2.445]:
                    hit=through(x,z)
                    if hit:bad.append([x,z,hit]);continue
                    if z!=1.67:continue
                    ends=[ray((x,-.017,z),v,.172)for v in [(-1,0,0),(1,0,0),(0,0,-1),(0,0,1)]]
                    apertures.append(dict(mid=[x,0,z],width=ends[0][-1]+ends[1][-1],height=ends[2][-1]+ends[3][-1],edges=ends))
            solids=[through(center,h)for h in [.65,1.67]]
            assert all(solids)
            panels.append(dict(side='东' if side==1 else '西',center=center,clearSamples=48,atEye=apertures,bars=solids))
    Q=probes['0.0'];wid=Q['东'][0][0]-Q['西'][0][0];height=Q['上'][0][2]-Q['下'][0][2]
    raw=dict(project=hashlib.sha256(obj.read_bytes()).hexdigest(),scene=scene.name,blender=bpy.app.version_string,
             frame=scene.frame_current,door=dict(samples=45*56,stations=probes,width=wid,height=height),
             windows=panels,issueCount=len(bad),issues=bad[:15],method='按求值后固定网格在正立面投射双侧视线。门框内横向45列纵向56行，每扇棂窗穿透6列8行共48个点，另查裙板、直条和人眼高度每处净空。固定窗不能通人。')
    print('samples',wid,height,'blocked',len(bad),bad[:2],flush=True)
    dump(stage('temple')/'threshold.json',raw)
    assert abs(wid-1.88)<.003 and abs(height-2.316)<.003 and not bad
run()
