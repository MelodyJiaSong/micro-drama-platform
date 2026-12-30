"""静态量尺层。母工程只读，等身代理与测量灯只存在于本进程。"""
import sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from edition import *
from lumina import camera,light,setup_gpu
from finish import simple
from bpy_extras.object_utils import world_to_camera_view
from datetime import datetime
def rgb(vec):
    return [round(float(x),5)for x in vec]
STATIONS={
    'hill': [('镇口',170,62),('岔口',154,60),('主路',150,60),('庙口',19,4),('上支',145,27),('下支',142,86),('鞍部',43,16),('上崖',94,-21),('低地',64,47)],
    'temple':[('山口',102,13),('廊外',77,15),('门西',75,15),('门东',79,15),('庙后',77,-5),('井前',59,11),('侧坡',63,24),('回旋',64,42),('下层',110,66),('盘道末',136,86)],
    'shrine_hall':[('门东',48,15),('门西',44,15),('内门',46,17),('殿中',46,6),('东侧',51,7),('西侧',41,10),('后龛',48,0),('缸侧',51,0)]}
REACH={'hill':['路牌','龙涎草','止血草'],
       'temple':['石井','白瓶','矮几','浅盘'],
       'shrine_hall':['陶碗','供桌','陶缸','香炉','倒匾','横倒残灯','门旁残灯','断栅','跪垫']}
# 身高和肩宽分别为 1.78 与 0.46 米。每个球心的净距以实测三角面距离为准。
ENVELOPE=[(.108,.086),(.233,.133),(.401,.147),(.602,.159),(.766,.185),(.927,.191),
          (1.072,.192),(1.251,.205),(1.395,.23),(1.479,.174),(1.594,.119),(1.672,.108)]
def station(x,y,h,ground,hard):
    z,face=ground.floor(x,y,h)
    if z is None:return dict(error='无承托')
    nearest=[]
    for dz,r in ENVELOPE:
        contact=hard.near((x,y,z+dz),6.)
        d=contact[2]if contact else 6.
        nearest.append((round(d-r,6),dz,contact[1]if contact else '大于6m'))
    edge=[]
    for i in range(24):
        a=tau*i/24
        g,name=ground.floor(x+.189*cos(a),y+.189*sin(a),z)
        if g is None:edge.append([i,None])
        else:edge.append([i,round(g-z,5)])
    hi=hard.ray((x,y,z+.042),(0,0,1),12)
    slopes=[e for _,e in edge if e is not None]
    return dict(xyz=rgb((x,y,z)),floor=face,clearance=min(nearest),rings=nearest,
            overhead=round(hi[2]+.042,5) if hi else '>12',
            support=edge,turn=bool(min(nearest)[0]>=0 and len(slopes)==24 and max(map(abs,slopes))<.18),
            supportChange=round(max(map(abs,slopes),default=99),5))
def assess(k,site,root,sha0,ground,hard):
    cells=load(root/(k+'_landings.json'))
    pts={(u,v):(x,y,z)for u,v,x,y,z,_ in cells}
    r=dict(project=sha0,area=k,spatial=sha(layout(k)),grid=sha(HERE/'game/sweep'/k/'grid.json'),
           walk=sha(root/(site+'_walk.json')),blender=bpy.app.version_string,pid=os.getpid(),date=datetime.now().astimezone().isoformat(),
           body=dict(height=1.78,shoulder=.46,rings=ENVELOPE,supportRadius=.189,supportDirections=24,spacing='m'),
           scope='原地站立与转身占地包络、周边24处足底支撑、触及与视线几何。低点只给出需要的肩高，未模拟持续表演。',stations={},access={},limit=[],issues=[])
    for name,u,v in STATIONS[k]:
        locid=min(pts,key=lambda p:math.dist(p,(u,v)))
        x,y,h=pts[locid]
        t=station(x,y,h,ground,hard)
        r['stations'][name]=dict(at=locid,requested=(u,v),**t)
        if not t.get('turn'):r['issues'].append(name+'不适合原地转身')
    if k=='temple':
        for j in range(-9,10):
            y=j*.11
            for x in [-.4,0,.4]:
                t=station(x,y,at('temple',x,y),ground,hard)
                r.setdefault('threshold',[]).append(t)
                if t.get('clearance',[-1])[0]<0 or not t.get('turn'):r['issues'].append(['过门',j,x])
    markers=load(layout(k))[k]['anchors']
    reachTargets=list(REACH[k])
    if k=='shrine_hall' and '西墙矮方木件' in markers:
        reachTargets.append('西墙矮方木件')
        r['westWood']=[]
        for uv0 in ((39,6),(38,5),(39,5),(40,6)):
            xyz0=pts[uv0]
            spot=station(*xyz0,ground,hard)
            r['westWood'].append(dict(uv=uv0,xyz=xyz0,station=spot))
            if spot.get('clearance',[-1])[0]<0 or not spot.get('turn'):
                r['issues'].append(['西墙增补实测',uv0,spot])
    for name in reachTargets:
        obj,*target=markers[name]
        target=V(target);ob=bpy.data.objects.get(obj)
        approach=[]
        for key in sorted(pts,key=lambda p:math.dist(pts[p][:2],target.xy))[:22]:
            base=V(pts[key])
            # 只测可接近面，井、案、陶器以实际外沿为准。
            reach=(target-base).xy.length
            if reach>2.45:break
            h=clip(target.z-base.z+.195,.568,1.429)
            shoulder=base+V((0,0,h))
            bias=target-shoulder;flat=V((bias.x,bias.y,0))
            if flat.length>.15:shoulder+=flat.normalized()*.132
            destination=target
            if ob:
                local=ob.matrix_world.inverted()@shoulder
                hit,closest,_,_=ob.closest_point_on_mesh(local)
                if hit:
                    surface_point=ob.matrix_world@closest
                    # 分组网格可能有别的物件，仅同一锚点的局部表面有效。
                    if (surface_point-target).length<({'石井':.93,'供桌':1.34,'断栅':.815,'矮几':.37}.get(name,.295)):destination=surface_point
            vector=destination-shoulder;span=vector.length
            obstruction=hard.ray(shoulder,vector.normalized(),max(.001,span-.027))
            fit=station(*base,ground,hard)
            approach.append(dict(uv=key,base=rgb(base),shoulder=rgb(shoulder),chestHeight=round(h,4),
                dest=rgb(destination),span=round(span,5),blocking=obstruction[1] if obstruction else '',
                stop=rgb(obstruction[0])if obstruction else None,bodyGap=fit.get('clearance',[None])[0],
                ability=bool(span<=.752 and not obstruction and fit.get('clearance',[-1])[0]>=0)))
        approach.sort(key=lambda q:(not q['ability'],bool(q['blocking']),q['span']))
        r['access'][name]=dict(anchor=obj,point=rgb(target),measures=approach[:5])
        if not approach or not approach[0]['ability']:r['limit'].append(name)
    return r
def body(name,origin,key,angle):
    rot=Euler((0,0,angle)).to_matrix()
    geo=Geo()
    def pt(x,y,z):return V(origin)+rot@V((x,y,z))
    def ell(x,y,z,r):
        geo.ball(pt(x,y,z),r,rot,n=20,m=12)
    def rod(a,b,s,t):geo.pole(pt(*a),pt(*b),s,t,18)
    ell(0,0,1.663,(.089,.099,.117))
    rod((0,0,1.425),(0,0,1.587),.077,.066)
    ell(0,0,1.269,(.176,.108,.238))
    ell(0,0,1.037,(.132,.102,.186));ell(0,0,.894,(.157,.11,.124))
    for sg in (-1,1):
        x=.101*sg
        rod((x*.7,0,.919),(x,-.012,.512),.084,.061)
        ell(x,-.013,.51,(.063,.066,.069))
        rod((x,-.012,.51),(x,.006,.109),.057,.039)
        ell(x,0,.369,(.063,.068,.138))
        ell(x,-.052,.058,(.052,.12,.058))
        ell(.159*sg,0,1.389,(.071,.075,.077))
        rod((.162*sg,0,1.392),(.198*sg,.013,1.091),.061,.042)
        ell(.198*sg,.013,1.091,(.045,.043,.046))
        rod((.198*sg,.013,1.091),(.187*sg,-.066,.835),.043,.03)
        ell(.187*sg,-.068,.786,(.036,.034,.071))
    return geo.item(name,key,'临时净空标尺',0,'scale',smooth=True)
def frame(k,r,hard,root):
    if k=='hill':
        stations=['岔口','主路'];eye=list(loc('hill',161,63,1.65));target=list(loc('hill',152,60,.93));lens=33
    elif k=='temple':
        stations=['门东','门西'];eye=[.28,-9.85,1.51];target=[-.16,1.12,1.317];lens=34
    else:
        stations=['殿中','东侧'];eye=[-.84,.562,1.533];target=[.28,8.52,1.139];lens=22
    obs=[]
    for i,name in enumerate(stations):
        base=V(r['stations'][name]['xyz'])
        angle=atan2(eye[0]-base.x,base.y-eye[1])
        obs.append(body('1.780 m · '+name,base,'临时量尺'+str(i),angle))
    s=bpy.context.scene;cam=camera('临时净空标尺','比例参照 '+k,eye,target,lens)
    s.camera=cam;s.view_settings.exposure=.955 if k=='hill'else .158 if k=='temple'else 1.336
    s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.cycles.samples=14;s.cycles.adaptive_threshold=.046;s.cycles.use_denoising=True
    s.cycles.max_bounces=5
    bpy.context.view_layer.update()
    r['proofCamera']=dict(eye=eye,target=target,lens=lens,subjects={})
    for i,name in enumerate(stations):
        p=V(r['stations'][name]['xyz']);hits=[]
        for h in [.076,.892,1.389,1.671,1.78]:
            spot=p+V((0,0,h));direction=spot-V(eye)
            obstruction=hard.ray(eye,direction.normalized(),direction.length-.019)
            uvx,uvy,z=world_to_camera_view(s,cam,spot)
            hits.append([h,round(uvx,5),round(uvy,5),obstruction[1]if obstruction else ''])
        bounds=[p[2]for p in hits]
        r['proofCamera']['subjects'][name]=dict(points=hits,projectedHeight=round(720*(max(bounds)-min(bounds)),1))
    r['spacing']=math.dist(*(r['stations'][name]['xyz'][:2]for name in stations))
    dst=root/'clearance'/(k+'.png')
    s.render.filepath=str(dst)
    bpy.ops.render.render(write_still=True)
    r['figure']=dict(path=dst.relative_to(REPO).as_posix(),sha256=sha(dst))
    for ob in obs+[cam]:bpy.data.objects.remove(ob,do_unlink=True)
def main(site):
    root=stage(site);source=master(site);h=sha(source)
    d=root/'clearance';d.mkdir(parents=True,exist_ok=True)
    assert h==load(root/(site+'_walk.json'))['project']
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
    setup_gpu(s)
    simple('临时量尺0','89C3CE',rough=.76);simple('临时量尺1','D59D60',rough=.68)
    ground=BV('walk');hard=BV('hard')
    for k in TITLES:
        if SITES[k]!=site:continue
        if (d/(k+'.json')).exists():
            assert load(d/(k+'.json'))['project']==h
            continue
        r=assess(k,site,root,h,ground,hard)
        stamp('站位',k,r['issues'],'待复核',r['limit'])
        dump(d/(k+'_grid.json'),r)
        frame(k,r,hard,root)
        assert h==sha(source)
        dump(d/(k+'.json'),r)
    if site=='temple'and (root/'fixture.json').exists():
        from focus743 import capture
        capture(s,source,root,h)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1])
