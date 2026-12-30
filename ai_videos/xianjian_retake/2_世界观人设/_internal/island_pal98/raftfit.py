"""在实走格中心让相邻叶片上下相错。检测每对相邻叶片全三角面及三处成人足底。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from supports import gap
from mathutils.bvhtree import BVHTree
import math

def plan(s):
    return {tuple(o['cell']):o for tag in ('maze.green','maze.ferry')for o in objects(s,tag)if title(o)in('接驳赭叶','浮行叶')}

def pads(s,m):
    d=plan(s)
    for (x,y),o in d.items():
        if o.data.users>1:o.data=o.data.copy()
        top=(x+y)%2==0
        o.location.z=(-.047 if top else -.080)+.00145*sin(x*11.75-y*1.74)
        v=o.data.vertices;n=(len(v)-2)//8
        assert n in(24,37)
        for i in range(n):
            tip=v[1+3*n+i].co
            a=math.atan2(tip.y,tip.x)
            u,w=cos(a),sin(a);r=min(hypot(tip.x,tip.y),.427)
            # 俩相邻格允许边缘俯视重叠，三维留缝。斜对角总直径小于对角线。
            if (x+(1 if u>0 else -1),y)in d:r=min(r,.359/(abs(u)+.00001))
            if (x,y-(1 if w>0 else -1))in d:r=min(r,.371/(abs(w)+.00001))
            wave=.0032+.00218*sin(a*5+x*.72+y*.71)+.00138*cos(a*8.3-y)
            for j,t in enumerate((.236,.604,.862,1,1,.929,.718,.254)):
                p=v[1+j*n+i].co
                p.x,p.y=u*t*r,w*t*r
                p.z=(t**4)*wave-(0,0,0,0,.0038,.005,.0072,.021)[j]
        o.data.update()
    bpy.context.view_layer.update()
    for cells in [m['maze']['photoCells']]:
        for q,p in cells:
            if tuple(q)in d:p[2]=d[tuple(q)].location.z
    for q,n,p in m.get('莲台叶路',[]):
        if tuple(q)in d:p[2]=d[tuple(q)].location.z
    m['湖岸复原']['ribs']=ribs(s,True)
    bpy.context.view_layer.update()

def fit(s,m,k,move):
    d=plan(s)
    bv={q:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])for q,o in d.items()}
    bad=[];count=0
    for x,y in d:
        for a,b in [(x+1,y),(x,y+1),(x+1,y+1),(x-1,y+1)]:
            if (a,b)in bv:
                count+=1
                cut=bv[x,y].overlap(bv[a,b])
                if cut:bad.append([(x,y),(a,b),len(cut)])
    assert not bad,bad[:12]
    stages=[];details=[]
    if k=='maze':
        targets=set()
        with cast_visible(s):
            candidates=[o for o in s.objects if o.type=='MESH'and o.get('part','').startswith('blocking.')]
            props=objects(s,'maze.green')+objects(s,'maze.ferry')
            ground=surface([o for o in props if o.type=='MESH'])
            def measure(feet):
                return [gap(o,ground)['distance'] for o in feet]
            for a in m['rehearsal']:
                if a['area']!='mazeleaf':continue
                p=V(a['origin'])
                q=min(d,key=lambda i:(d[i].location-p).length)
                assert q in ((55,12),(80,11),(87,17)),q
                targets.add(q)
                bodies=[o for o in candidates if math.hypot(o.matrix_world.translation.x-p.x,o.matrix_world.translation.y-p.y)<1.09]
                feet=[o for o in bodies if '左足'in o.name or '右足'in o.name]
                assert len(feet)==2,(q,len(bodies),[o.name for o in feet])
                lift=V((0,0,0))
                def up(delta):
                    nonlocal lift
                    for o in bodies:
                        if o.parent not in bodies:o.location+=delta
                    lift+=delta
                    bpy.context.view_layer.update()
                if move:
                    r=d[q].location
                    mid=sum((o.matrix_world.translation for o in feet),V())*.5
                    up(V((r.x-mid.x,r.y-mid.y,r.z-p.z)))
                    up(V((0,0,.000235-min(measure(feet)))))
                    # 叶脉是真实几何。先测足模全表面，再找不相交的最近距离。
                    def overlap():return len(surface(feet).overlap(ground))
                    if overlap():
                        lo=lift.z;hi=lo+.012
                        up(V((0,0,hi-lift.z)))
                        assert not overlap()
                        for _ in range(11):
                            z=(lo+hi)/2
                            up(V((0,0,z-lift.z)))
                            if overlap():lo=z
                            else:hi=z
                        up(V((0,0,hi+.000145-lift.z)))
                    a['origin']=list(p+lift)
                    a['joints']={n:list(V(t)+lift)for n,t in a['joints'].items()}
                space=measure(feet)
                overlap_count=len(surface(feet).overlap(ground))
                print('到叶',q,len(bodies),'双足',space,'穿模',overlap_count,'移动',list(lift),flush=True)
                assert not overlap_count and min(space)>-1.e-5 and max(space)<.0075,(q,space)
                stages.append(dict(cell=q,person=a['origin'],feet=[o.name for o in feet],distance=space,hit=overlap_count))
            assert len(targets)==3
        for name in ['mazestart','mazeleaf','leafboard','leafride','leafturn']:
            details.append((name,m['cameras'][name+'_plan']['span']))
    print('叶体互检',len(d),count,len(bad),flush=True)
    return dict(leaves=len(d),pairs=count,cut=bad,feet=stages,plans=details)
def update(s,m,k):
    random.seed(17375)
    pads(s,m)
    if k=='maze':
        # 以清晰母图实测比例复核主叶，保持在同一中心。堤侧广角避开山口真实林木。
        camera(s,m,'mazeleaf_plan',(-39.77,-88.359,50),(-39.77,-88.359,0),32,8.76)
        camera(s,m,'mazestart_wide',(-37.322,-117.367,3.235),(-33.771,-111.047,.42),21.8)
        camera(s,m,'mazestart_plan',(-33.67,-110.865,57),(-33.67,-110.865,0),32,16.94)
    m['浮叶间隔']=fit(s,m,k,True)
    s['叶路说明']='按交错水位还原叶缘。实走点不变，静态摆位以真实叶面及叶脉承托，渡叶运动不在本工程。'
    if k=='maze_open':test19(s,m)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        if(folder/(k+'.blend')).exists():raise FileExistsError(k)
        _,m,s=load(src,k)
        update(s,m,k)
        persist(folder,k,s,m)
