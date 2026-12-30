"""独立后台 Blender。复读审查人选定工程，按审查人的坐标实测，永不保存母工程。"""
from pathlib import Path
import sys,os,datetime
sys.path.insert(0,str(Path(__file__).resolve().parent))
from walkcheck import *
def digital(p):return [round(float(x),6)for x in p]
def observed(camera):
    m=camera.matrix_world
    return dict(eye=digital(m.translation),forward=digital(m.to_quaternion()@V((0,0,-1))),near=camera.data.clip_start,
                far=camera.data.clip_end,lens=camera.data.lens,field=camera.data.type,focus=camera.data.dof.focus_distance,
                fstop=camera.data.dof.aperture_fstop if camera.data.dof.use_dof else None,
                target=list(camera.get('落点',())),exposure=camera.get('曝光'))
def inspect(work,folder,request,src):
    t=datetime.datetime.now().astimezone().isoformat()
    begin=sha(src)
    assert begin==request['project']['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert Path(bpy.data.filepath).samefile(src)
    data=dict(pid=os.getpid(),version=bpy.app.version_string,started=t,project=begin,request=sha(folder/'request.json'),
              name=s.name,location=list(s.get('世界偏移·以坡为零',())),units=s.unit_settings.system,scale=s.unit_settings.scale_length,
              dependencies=list(bpy.utils.blend_paths(absolute=True,packed=False,local=True)),
              libraries=[l.name for l in bpy.data.libraries],markers=[(v.frame,v.name)for v in s.timeline_markers],
              geometryTypes=dict(Counter(o.type for o in s.objects)),areas=list(g.name for g in s.collection.children),
              texture={},materials={},states={},cameras={},landmarks={},probe=[],walls=[],snapshots=[])
    for im in bpy.data.images:
        if im.source=='FILE' and im.users:
            data['texture'][im.name]=dict(size=list(im.size),packed=bool(im.packed_file),colorspace=im.colorspace_settings.name,
                                           sha256=hashlib.sha256(im.packed_file.data).hexdigest() if im.packed_file else None)
    for mat in bpy.data.materials:
        if not mat.users:continue
        data['materials'][mat.name]=dict(color=digital(mat.diffuse_color),nodes=dict(Counter(q.type for q in mat.node_tree.nodes))if mat.use_nodes else {})
    for n,label in data['markers']:
        s.frame_set(n);bpy.context.view_layer.update()
        data['states'][label]=dict(frame=n,sun=[dict(name=o.name,energy=o.data.energy,color=digital(o.data.color),
              towards=digital(o.matrix_world.to_quaternion()@V((0,0,-1))))for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN'])
    s.frame_set(1);bpy.context.view_layer.update()
    data['totalTriangles']=sum(len(o.data.loop_triangles)for o in s.objects if o.type=='MESH'and not o.hide_render)
    data['meshKeys']=[o.name for o in s.objects if o.type=='MESH'and (o.animation_data or o.data.animation_data)]
    dep=bpy.context.evaluated_depsgraph_get()
    layout=REPO/request['layout']['path'];assert sha(layout)==request['layout']['sha256']
    for k,rawarea in load(layout).items():
        info=data['landmarks'][k]={}
        for key,(name,*spot)in rawarea['anchors'].items():
            ob=s.objects.get(name)
            if ob is None:
                info[key]=dict(name=name,missing=True)
                continue
            lo,hi=bbox(ob)
            evaluated,tris=raw(ob,dep)
            distances=np.linalg.norm(evaluated-np.array(spot),axis=1)
            info[key]=dict(name=ob.name,spot=spot,closestVertex=digital(evaluated[np.argmin(distances)]),rangeToVertex=float(distances.min()),
                           box=[digital(lo),digital(hi)],boxError=boxdistance(spot,lo,hi),facets=len(tris),material=[m.name for m in ob.data.materials if m])
    for c in s.objects:
        if c.type=='CAMERA':data['cameras'][c.name]=observed(c)
    stamp('重新读盘',src.name,begin,'物件',data['geometryTypes'],'三角面',data['totalTriangles'])
    stamp('单位',data['units'],data['scale'],'外部依赖',data['dependencies'],'图像',len(data['texture']))
    hard=BV('hard');ground=BV('walk')
    k=request['area']
    evidence=load_grid(k)
    data['recheck']=dict(tileCount=0,outside=[],noSupport=[],surfaceSamples=0,rigidHits=[],nearest={},minHeight=99,maxHeight=-99)
    report=data['recheck']
    zlist=[(.15,.094),(.31,.124),(.654,.145),(.86,.185),(1.23,.21),(1.395,.225),(1.646,.132)]
    pts=set(map(tuple,evidence['seen']))
    for a,b in sorted(pts):
        x,y,h=loc(k,a,b);z,obj=ground.floor(x,y,h)
        report['tileCount']+=1
        if z is None:report['noSupport'].append([a,b]);continue
        if abs(z-h)>.102:report['outside'].append([a,b,z-h])
        report['minHeight']=min(report['minHeight'],z)
        report['maxHeight']=max(report['maxHeight'],z)
        for h,r in zlist:
            touch=hard.near((x,y,z+h),r+.196)
            report['surfaceSamples']+=1
            if touch:
                point,label,dist=touch
                gap=dist-r
                if label not in report['nearest'] or gap<report['nearest'][label][0]:
                    report['nearest'][label]=[round(gap,6),[a,b],h,digital(point)]
                if gap<-.002:report['rigidHits'].append([label,round(gap,6),a,b,h])
    stamp('实际静态复测',report['tileCount'],len(report['noSupport']),len(report['outside']),len(report['rigidHits']))
    for p in request['points']:
        u,v=p
        x,y,h=loc(k,u,v);z,name=ground.floor(x,y,h)
        result=dict(cell=p,inGame=(u,v)in pts,expected=[x,y,h],ground=z,surface=name)
        walls=[]
        if z is not None:
            for level in [.33,1.317,1.67]:
                origin=V((x,y,z+level))
                hits=[]
                for axis in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
                    ray=hard.ray(origin,axis,50)
                    hits.append(([round(ray[2],5),ray[1]] if ray else None))
                walls.append(dict(height=level,order='东 西 北 南 上',rays=hits))
        result['surroundings']=walls
        data['probe'].append(result)
        stamp('选点光线',p,None if z is None else round(z,3),name,walls[-1]if walls else None)
    def cross(a,b):
        d=V(b)-V(a)
        assert d.length>.001
        choices=[]
        for ob in [ground,hard]:
            row=ob.ray(a,d.normalized(),d.length)
            if row:choices.append(dict(distance=row[2],name=row[1],point=digital(row[0])))
        return sorted(choices,key=lambda z:z['distance'])
    for seq in request['rays']:
        result=dict(origin=seq[:3],end=seq[3:],hits=cross(seq[:3],seq[3:]))
        data['walls'].append(result);stamp('自选射线',result)
    del hard,ground
    if request['views']:
        from lumina import camera
        from press import render
        names=[]
        for i,r in enumerate(request['views']):
            if isinstance(r,str):c=s.objects[r]
            else:
                c=camera('核查临时摄影机',f'field_{i}',r[:3],r[3:6],r[6]);c['曝光']=r[7]
            names.append(c.name);bpy.context.view_layer.update()
            data['snapshots'].append([c.name,observed(c)])
        render(s,folder,names,request['size'],request['samples'])
    data['closed']=datetime.datetime.now().astimezone().isoformat()
    data['unchanged']=sha(src)==begin
    dump(folder/'measured.json',data)
if __name__=='__main__':
    f=Path(sys.argv[sys.argv.index('--')+1])
    request=load(f/'request.json')
    inspect(f.parent,f,request,REPO/request['project']['path'])
