"""在当前打开的工程内建真实多边形 BVH。实机走格和剧用动作碰撞分开。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri
from collections import Counter
from itertools import pairwise
from bisect import bisect_right
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        while b:=f.read(1024**2):h.update(b)
    return h.hexdigest()
def bbox(o):
    corners=[o.matrix_world@V(q)for q in o.bound_box]
    return tuple(min(p[i]for p in corners)for i in range(3)),tuple(max(p[i]for p in corners)for i in range(3))
def boxdistance(p,lo,hi):return math.dist(p,[clip(t,a,b)for t,a,b in zip(p,lo,hi)])
def estate(obj,group='hard'):
    role=obj.get('功能')
    if obj.type!='MESH' or obj.hide_render:return False
    if group=='walk':return role in ('ground','floor')
    if group=='border':return role=='border'
    if group=='base':return role=='ground'
    if group=='furniture':return role in ('wall','prop','trunk','overhead','rootstone') or role=='soft' and obj.name=='褪红跪垫'
    if group=='woody':return role=='canopy'and '树皮'in obj.name
    if group=='sand':return role in ('litter','roots')
    return bool(estate(obj,'furniture')or estate(obj,'woody'))
def raw(obj,deps):
    ev=obj.evaluated_get(deps)
    m=ev.data
    v=np.empty(3*len(m.vertices),'f');q=np.empty(3*len(m.loop_triangles),'i')
    m.vertices.foreach_get('co',v);m.loop_triangles.foreach_get('vertices',q)
    M=np.asarray(ev.matrix_world,'f')
    return v.reshape(-1,3)@M[:3,:3].T+M[:3,3],q.reshape(-1,3)
class BV:
    def __init__(self,group,extra=None):
        deps=bpy.context.evaluated_depsgraph_get()
        vs=[];ts=[];self.end=[];self.labels=[];i=j=0
        for o in bpy.context.scene.objects:
            if not estate(o,group):continue
            if extra and not extra(o):continue
            v,q=raw(o,deps)
            if not len(q):continue
            vs.append(v);ts.append(q+i)
            i+=len(v);j+=len(q)
            self.labels.append(o.name);self.end.append(j)
        self.n=j
        if not vs:self.bvh=None;return
        self.bvh=BVHTree.FromPolygons(np.concatenate(vs,0).tolist(),np.concatenate(ts,0).tolist(),all_triangles=True)
        stamp(group,'tri',j)
    def label(self,i):
        return self.labels[bisect_right(self.end,i)] if i is not None else '—'
    def ray(self,p,direction,limit=12):
        if self.bvh is None:return None
        q,n,i,d=self.bvh.ray_cast(p,direction,limit)
        if q is None:return None
        return q,self.label(i),d
    def near(self,p,d=4):
        if not self.bvh:return None
        q,n,i,md=self.bvh.find_nearest(p,d)
        if q is None:return None
        return q,self.label(i),md
    def floor(self,x,y,guess):
        row=self.ray((x,y,guess+.46),(0,0,-1),1.3)
        return (row[0][2],row[1])if row else (None,None)
def hard_floor(ground,hard,site,output):
    grid=load_grid(site);serial=HERE/'game/sweep'/site/'grid.json'
    pts=set(map(tuple,grid['seen']))
    blocks=set(map(tuple,grid['blocked']))
    faces=Counter();checks=Counter()
    report=dict(site=site,grid=sha(serial),standing=len(pts),neighbours=0,blocked=len(blocks),hits=[],missed=[],gaps=[],obstructions=[],floor_issues=[],narrow=[],extrema={})
    coords={}
    # 站立模型，身高 1.78 m，肩宽 46 cm，胸宽 42 cm。按直径分段包络；足半径 9 cm。
    rings=[(.135,.09),(.286,.124),(.496,.132),(.68,.157),(.861,.186),(1.04,.206),(1.21,.209),(1.39,.23),(1.533,.193),(1.658,.125)]
    smallest=(8,None);minima={};g_max=(0,0);slope=(0,0)
    samples=[]
    def check(x,y,h,tag):
        nonlocal smallest
        for z,r in rings:
            checks['distance']+=1
            near=hard.near((x,y,h+z),r+.32)
            if not near:continue
            q,name,dist=near
            margin=round(dist-r,5)
            if margin<smallest[0]:smallest=(margin,(tag,z,name,list(q)))
            if name not in minima or margin<minima[name][0]:minima[name]=(margin,[tag,z,list(q)])
            if margin<-.0015:return [tag,z,margin,name]
        return None
    for p in sorted(pts):
        x,y,h=loc(site,*p)
        z,name=ground.floor(x,y,h)
        if z is None or abs(z-h)>.10:
            report['floor_issues'].append([p,h,z,name]);continue
        if abs(z-h)>g_max[0]:g_max=(abs(z-h),[p,h,z,name])
        coords[p]=(x,y,z)
        faces[name]+=1
        hit=check(x,y,z,p)
        if hit:report['hits'].append(hit)
        for dx,dy in [(0,.094),(0,-.094),(.094,0),(-.094,0)]:
            toe,role=ground.floor(x+dx,y+dy,h)
            if toe is None or abs(toe-z)>.19:
                report['floor_issues'].append([p,dx,dy,z,toe,role])
            checks['foot']+=1
        samples.append([*p,round(x,5),round(y,5),round(z,5),name])
    for p in sorted(pts):
        u,v=p
        for q in [(u+1,v),(u,v+1)]:
            if q not in pts:continue
            report['neighbours']+=1
            if not (p in coords and q in coords):continue
            a=V(coords[p]);b=V(coords[q])
            if abs(a.z-b.z)>.218:report['gaps'].append([p,q,a.z,b.z])
            n=math.ceil((b-a).xy.length/.165)
            last=a.z
            for j in range(1,n+1):
                x,y,h=a.lerp(b,j/n)
                z,name=ground.floor(x,y,h);checks['edge']+=1
                if z is None or abs(z-last)>.21:
                    report['gaps'].append([p,q,j,last,z]);break
                if abs(z-last)>slope[0]:slope=(abs(z-last),[p,q,j,name])
                if j!=n:
                    hit=check(x,y,z,(p,q,j))
                    if hit:report['obstructions'].append(hit);break
                last=z
    reasons=Counter()
    props=[]
    for p in sorted(blocks):
        x,y=xy(site,*p)
        u,v=p
        if site=='shrine_hall':
            h=0.
        else:
            h=surface(site).sample(x,y)
        distances=[hard.near((x,y,h+dh),.34)for dh in (.068,.142,.311,.525,.847,1.2,1.786)]
        closest=min([r for r in distances if r],key=lambda v:v[-1],default=None)
        reason='有实体邻近' if closest else '原版地图界或触发限制，不加透明墙'
        if not closest and site=='shrine_hall':
            if 38<=u<=55 and -4<=v<=18:
                reason='低矮、移位或损坏陈设，需逐格核查'
        reasons[reason]+=1
        props.append([u,v,round(x,3),round(y,3),round(h,3),reason,[closest[1],round(closest[-1],4)]if closest else None])
    report.update(extrema=dict(minimum=smallest,maxProjectionError=g_max,maxSubstep=slope),checks=dict(checks),support=dict(faces),
                  process='重新打开母工程，求值后求三角形BVH。站高1.78 m，10段球包络半径9…23 cm，足掌四向9.4 cm落地探针，邻步中心间距≤16.5 cm。只把刚性几何与主干计入硬碰撞，柔软地被及可拾取道具另验。')
    dump(output/(site+'_landings.json'),samples)
    dump(output/(site+'_limit.json'),dict(labels=dict(reasons),data=props))
    dump(output/(site+'_margins.json'),minima)
    summary={k:len(report[k]) for k in ('hits','missed','gaps','obstructions','floor_issues','narrow')if report[k]}
    stamp(site,report['standing'],report['neighbours'],report['blocked'],summary,'min',smallest,'step',slope)
    return report,summary
def check(site,directory):
    ground=BV('walk');hard=BV('hard')
    layout=directory/(site+'_layout.json')
    project=Path(bpy.data.filepath)
    assert project.is_file()
    out=dict(site=site,project=sha(project),layout=sha(layout)if layout.exists()else None,issues=[],triangles=dict(floors=ground.n,obstacles=hard.n))
    directory.mkdir(exist_ok=True,parents=True)
    for k in TITLES:
        if SITES[k]!=site:continue
        test,bad=hard_floor(ground,hard,k,directory)
        out[k]=test
        if bad:out['issues'].append({k:bad})
    dump(directory/(site+'_walk.json'),out)
if __name__=='__main__':
    file,site,directory=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.open_mainfile(filepath=str(HERE/file))
    check(site,HERE/directory)
