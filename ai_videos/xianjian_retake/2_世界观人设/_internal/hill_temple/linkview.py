"""可在空白 Blender 中载入两场，引用现有文件，不保存第三份工程。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from lumina import camera
from edition import stage as folder,master,REV
def arm(k,stage,offset,measure):
    with bpy.data.libraries.load(str(stage/(k+'.blend')),link=False) as (src,dst):
        public=[n for n in src.collections if len(n)>4 and n[0:2].isdigit() and n[2:5]==' · ']
        dst.scenes=src.scenes[:1]
    scene=dst.scenes[0]
    master=col('联看 / '+k)
    keep=[]
    for group in list(scene.collection.children):
        blocked=group.name.startswith(('02 ·','70 ·','71 ·','72 ·','90 ·'))
        if k=='temple'and group.name.startswith(('60 ·','05 ·')):blocked=True
        if blocked:continue
        master.children.link(group)
        keep.append(group)
    selected=[]
    main=None
    for ob in list(master.all_objects):
        if ob.get('功能')=='ground':main=ob
        if ob.parent:continue
        if ob.get('功能')=='ridge'and not ob.name.startswith('群山'):ob.hide_render=True
        ob.location+=V(offset)
        selected.append(ob)
    if k=='hill':
        bpy.context.scene.world=scene.world
        bpy.context.scene.view_settings.exposure=scene.view_settings.exposure
    if main is None:raise LookupError(k)
    bpy.context.view_layer.update()
    pts,tris=raw(main,bpy.context.evaluated_depsgraph_get())
    edges=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
    edges.sort(axis=1)
    unique,N=np.unique(edges,return_counts=True,axis=0)
    border=unique[N==1]
    points=pts[np.unique(border)]
    return pts,tris,points,main
def combine(edition,measure):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base=HERE/edition
    h=arm('hill',folder('hill',edition),(0,0,0),measure)
    t=arm('temple',folder('temple',edition),stage_offset(),measure)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.view_settings.view_transform='AgX'
    scene.camera=camera('联看 / 摄影机','西行至庙',loc('hill',23,5.1,1.51),V(H_GATE+(13.68485,))+V((-4,-.46,1.23)),27)
    camera('联看 / 摄影机','回望坡口',V(stage_offset())+V((18.246,-1.767,1.473)),V(stage_offset())+V((21.914,-.832,1.082)),36)
    camera('联看 / 摄影机','上下两图',(-35,-19,171),(-35,-19,1),26,234)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.clip_end=1900
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.color_type='MATERIAL'
                area.spaces.active.region_3d.view_perspective='CAMERA'
    bpy.context.view_layer.update()
    def ids(points):return {(round(x*1000),round(y*1000)):p for p in points for x,y,z in [p]}
    m,n=ids(h[2]),ids(t[2])
    js=set(m)&set(n)
    assert len(js)>30,len(js)
    gaps=[math.dist(m[pt],n[pt])for pt in js]
    # 只有联看内存副本归零。不同原点的 float32 舍入可形成数微米裂隙，不能靠扩大检测阈值忽略。
    mapped=t[0].copy()
    for v in mapped:
        key=round(v[0]*1000),round(v[1]*1000)
        if key in js:v[:]=m[key]
    ob=t[3];ob.matrix_world=Matrix.Identity(4)
    ob.data.vertices.foreach_set('co',np.ascontiguousarray(mapped,'f').ravel());ob.data.update()
    bpy.context.view_layer.update()
    reread,_=raw(ob,bpy.context.evaluated_depsgraph_get())
    after=ids(reread)
    assert set(js)<=set(after)
    fixed=[math.dist(m[pt],after[pt])for pt in js]
    assert max(fixed)==0
    if not measure:return
    c0,hgate=H_GATE,loc('hill',17.5,4.5)
    edge=V(loc('temple',104.5,12.5))+V(stage_offset())
    def labels(vx,fx):
        p=vx[fx].mean(axis=1)
        return set(map(tuple,np.round(p*1000).astype('i')))
    duplicates=labels(h[0],h[1])&labels(t[0],t[1])
    walk=BV('walk');hard=BV('hard')
    cam=scene.camera
    checks=[];troubles=[]
    for y in [-.59,-.28,.0,.37,.598]:
        prev=None
        for i in range(89):
            x=c0[0]+(i-44)*.101
            j=c0[1]+y
            query=walk.ray((x,j,hgate[2]+2),(0,0,-1),4)
            if not query:
                troubles.append([x,j,'悬空']);continue
            current=query[0].z
            if prev is not None and abs(current-prev)>.06:troubles.append([x,j,'台差',current-prev])
            for z,r in [(.1,.092),(.33,.118),(.54,.137),(.86,.158),(1.067,.19),(1.41,.23),(1.663,.117)]:
                hit=hard.near((x,j,current+z),r)
                if hit:troubles.append([x,j,z,hit[1],hit[2]-r])
            checks.append((x,j,current,query[1]))
            prev=current
    report=dict(instances={k:sha(master(k,edition))for k in ['hill','temple']},offset=stage_offset(),hill=hgate,templeWorld=list(edge),anchorError=math.dist(hgate,edge),sharedVertices=len(js),maxSeamOffset=max(gaps),duplicateTriangles=len(duplicates),groundTriangles=len(h[1])+len(t[1]),crossings=checks,issues=troubles)
    report.update(maxSeamAfterSnap=max(fixed),snap='只对联看内存副本按共享点逐点对齐，母工程分别保持局部坐标')
    dump(base/'joined.json',report);stamp('接缝',len(js),max(gaps),max(fixed),len(duplicates),len(troubles))
if __name__=='__main__':
    q=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else[]
    combine(q[0]if q else REV,bool('--measure'in q))

