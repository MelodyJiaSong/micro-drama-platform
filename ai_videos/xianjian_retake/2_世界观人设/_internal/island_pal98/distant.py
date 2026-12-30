"""重接林带合并网格中的断节。在原实体端点之间放样，宿主、相机、固定物与通路保持不动。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from memorial import *
from bronzework import sweep
from stonefinish import finish
def centroid(ring):return sum(ring,V())/len(ring)
def repair(o,bark,lowest_y=32):
    g=o.data
    mids=[]
    for face in g.polygons:
        if len(face.vertices)!=10:continue
        # 每根旧段的十边端盖为奇数列。相邻偶数列对应底圈。
        end=list(face.vertices)
        low=[k-1 for k in end]
        a,b=[[g.vertices[k].co.copy()for k in ring]for ring in (low,end)]
        u,v=centroid(a),centroid(b)
        r,t=(sum((x-c).length for x in ring)/10 for ring,c in [(a,u),(b,v)])
        assert r>t and t>.006 and v.z>u.z,(o.name,r,t,u,v)
        mids.append((u,v,r,t,set(low+end)))
    if not mids:return []
    assert len(mids)%6==0,(o.name,len(mids))
    removed=set();pts=[];faces=[];reports=[]
    n=36
    for i in range(0,len(mids),6):
        seq=mids[i:i+6]
        root,tip=seq[0][0],seq[-1][1]
        if (o.matrix_world@root).y<lowest_y:continue
        heights=[a[0] for a in seq]+[tip]
        gaps=[];radii=[seq[0][2]]
        for j in range(1,6):
            prev,cur=seq[j-1],seq[j]
            gaps.append((prev[1]-cur[0]).length)
            heights[j]=prev[1].lerp(cur[0],.5)
            radii.append((prev[3]+cur[2])/2)
        radii.append(seq[-1][3])
        for _,_,_,_,idx in seq:removed.update(idx)
        phase=root.x*.38+root.y*.91;curve=sweep(heights,9)
        rolls=sweep([(a,0,0)for a in radii],9)
        ind=None
        for k,(p,rad)in enumerate(zip(curve,rolls)):
            tangent=(curve[min(k+1,len(curve)-1)]-curve[max(k-1,0)]).normalized()
            ex=V((1,0,0));u=(ex-tangent*tangent.dot(ex)).normalized();v=tangent.cross(u)
            ring=[]
            for j in range(n):
                a=tau*j/n
                base=rad.x*(1+.05*cos(4*a+phase+p.z*.53)+.029*sin(9*a-phase+p.z*.34)+.017*sin(17*a+p.z*3.433))
                base*=1+.15*math.exp(-k*.34)*cos(a*6+phase)
                ring.append(p+(cos(a)*u+sin(a)*v)*base)
            ind=extend(pts,ring,ind,faces,cap=k+1==len(curve))
        reports.append(dict(name=o.name,root=list(o.matrix_world@root),tip=list(o.matrix_world@tip),prior=max(gaps),sections=len(curve),sides=n))
    if not reports:return []
    mapping={}
    for p in g.vertices:
        if p.index not in removed:mapping[p.index]=len(pts);pts.append(p.co.copy())
    for f in g.polygons:
        if f.vertices[0]in removed:continue
        faces.append(tuple(mapping[i]for i in f.vertices))
    replace(o,pts,faces,bark,True)
    return reports

def forest(s,m):
    art=[finish('墓庭青栲 · '+str(j),t,4.118,195,.0047,(.52,.76),(2.54,2.14,.535),moss='37402B') for j,t in enumerate([
        ['151C16','2D3026','454439','575948'],['171A15','2E2D23','393933','524F41'],['111610','262921','3B4232','555549']])]
    results=[]
    for i,o in enumerate(list(s.objects)):
        if o.get('part')=='outside.bank'and o.name.startswith('林岸远景')and o.type=='MESH':
            results.extend(repair(o,art[i%3]))
    assert len(results)>=10,len(results)
    print('接缝实测',len(results),max(a['prior']for a in results),flush=True)
    m['岸林修补']=results
    # 让墓丘边缘从地被中读出来。标高、脚底、遮挡和前景摄影机都由原有脚本重新测。
    dark=finish('雨后土壤 · 细苔',['101811','263026','455534','75783F'],2.88,287,.0027,(.57,.79),(1.51,1.27,1.22),moss='455235',damp=True)
    light=finish('覆土苔块 · 茶青',['101814','31422A','596031','989349'],5.06,371,.0044,(.58,.85),(1.66,1.51,1.31),moss='36482D')
    mud=finish('新冢 · 湿润腐殖',['191B17','302920','42342B','766350'],4.61,224,.0046,(.48,.69),(1,1.55,1.93),moss='352F1C',damp=True)
    for o in s.objects:
        if o.type=='MESH'and o.get('part','').startswith('tomb.'):
            if o.name.startswith(('东回转草径','西回转草径','墓园草地')):put(o,dark)
            elif o.name.startswith('覆土'):put(o,light if o.get('part')=='tomb.grave0'else mud)
        if o.type=='LIGHT'and o.name.startswith(('背阴树隙','碑侧拂光')):
            o.data.energy*=1.38
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,v,*keys=sys.argv[sys.argv.index('--')+1:]
    path=D/v;path.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        forest(s,m)
        persist(path,k,s,m)
