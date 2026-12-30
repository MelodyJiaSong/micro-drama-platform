"""墓园细树表皮。用原网格的十五段轴线、直径和树根位置拟合一张无中隔的表面。"""
import os,sys,json,math,hashlib
sys.path.insert(0,os.path.dirname(__file__))
from math import sin,cos,tau
import bpy
from mathutils import Vector as V
from levels import D,load,persist
from grovegraves import recheck
from sacred_stone import place_data

def pieces(g):
    graph=[[]for _ in g.vertices]
    for edge in g.edges:
        a,b=edge.vertices;graph[a].append(b);graph[b].append(a)
    seen=set()
    for x in range(len(graph)):
        if x in seen:continue
        batch={x};queue=[x]
        while queue:
            for y in graph[queue.pop()]:
                if y not in batch:batch.add(y);queue.append(y)
        seen.update(batch)
        yield batch

def fit(o,seed):
    old=o.data
    assert len(o.material_slots)==1 and not o.modifiers
    mx=o.matrix_world.copy();inv=mx.inverted()
    ws=[mx@v.co for v in old.vertices]
    sections=[];remove=set()
    for part in pieces(old):
        # 仅主枝的旧轮廓使用十七棱。原支根、侧枝与枝梢按索引保留。
        if len(part)!=34:continue
        iv=sorted(part,key=lambda i:ws[i].z)
        row=[]
        for ring in [iv[:17],iv[17:]]:
            q=sum((ws[i] for i in ring),V())/17
            radii=[(ws[i]-q).length for i in ring]
            assert max(radii)-min(radii)<.00003,(o.name,radii)
            row.append((q,sum(radii)/len(radii)))
        sections.append(row);remove.update(part)
    sections.sort(key=lambda t:t[0][0].z)
    assert len(sections)==15
    gaps=[(a[1][0]-b[0][0]).length for a,b in zip(sections,sections[1:])]
    assert max(gaps)<.000019,gaps
    path=[r[0][0]for r in sections]+[sections[-1][-1][0]]
    radii=[sections[0][0][1]]+[(a[1][1]+b[0][1])*.5 for a,b in zip(sections,sections[1:])]+[sections[-1][-1][1]]
    keep=[i for i in range(len(ws)) if i not in remove]
    ids=dict(zip(keep,range(len(keep))))
    v=[old.vertices[i].co.copy() for i in keep];f=[];smooth=[]
    for p in old.polygons:
        if p.vertices[0] in remove:continue
        f.append([ids[i]for i in p.vertices]);smooth.append(p.use_smooth)
    n=48;k=6
    base=len(v);p0=len(f)
    phase=seed*2.398927
    knots=[]
    for j in range(15*k+1):
        u=min(14,j//k);z=j/k-u
        a,b,c,d=[path[max(0,min(i,15))] for i in (u-1,u,u+1,u+2)]
        # 各高度的轴心插值经过旧树干中心，在节点上保持一阶导数连续。
        if u==0:a=b*2-c
        if u==14:d=2*c-b
        centre=.5*(2*b+(c-a)*z+(2*a-5*b+4*c-d)*z*z+(-a+3*b-3*c+d)*z**3)
        h=centre.z-path[0].z
        radius=(1-z)*radii[u]+z*radii[u+1]
        if u==0:radius=radii[1]+(radii[0]-radii[1])*(1-z)**1.55
        for i in range(n):
            q=tau*i/n
            twist=q+.112*sin(.967*h+phase)+.038*sin(4.991*h-.41*phase)
            furrow=.023*cos(7*twist+phase)+.013*sin(13*twist-.349*h)+.008*cos(21*twist-.732*phase)
            flare=.086*cos(6*q+phase)*math.exp(-h*5.98)
            r=radius*(1+furrow+flare)
            v.append(inv@(centre+V((cos(q)*r,sin(q)*r,0))))
            if j:
                x=base+(j-1)*n+i;y=base+(j-1)*n+(i+1)%n
                f.append((x,y,y+n,x+n));smooth.append(True)
        if not j%k:
            pos=sum((mx@p for p in v[-n:]),V())/n
            knots.append((pos-path[j//k]).length)
    f.extend((list(range(base+n-1,base-1,-1)),list(range(len(v)-n,len(v)))))
    smooth.extend([False,False])
    g=bpy.data.meshes.new('墓道细树 · 连皮 '+str(seed))
    g.from_pydata(v,[],f)
    assert not g.validate() and len(g.polygons)==len(smooth)
    g.polygons.foreach_set('use_smooth',smooth);g.update()
    place_data(o,g)
    assert max(knots)<.00004,knots
    comp=list(pieces(g));shaft=[p for p in comp if base in p]
    assert len(shaft)==1 and len(shaft[0])==91*n
    assert sum(len(p.vertices)>10 for p in g.polygons)==2
    assert all(p.use_smooth and len(p.vertices)==4 for p in list(g.polygons)[p0:-2])
    for j in range(1,15*k):
        face=g.polygons[p0+n*j];x=mx@g.vertices[base+j*n].co
        assert face.normal.x>0 or (face.normal.dot(inv.to_3x3()@V((1,0,0)))>0)
    o['细树外皮']='连续放样九十段，树芯保留原阻挡格线，树根与侧枝沿用原物。仅在地底和梢端封口。'
    digest=hashlib.sha256(repr([[round(x,6) for x in t]for t in v]).encode()).hexdigest()
    return dict(对象=o.name,主干截面=91,密封端=2,内部分隔=0,完整侧面=len(g.polygons)-p0-2,保留支根枝梢=len(comp)-1,原中轴接点差=max(gaps),接点漂移=max(knots),沿轴原半径=radii,相对坐标指纹=digest)

def assemble(s,m):
    report=[]
    for idx,b in enumerate(m['后园阻挡']):
        if b['label']!='细树':continue
        assert len(b['objects'])==1
        obj=s.objects[b['objects'][0]]
        report.append(fit(obj,idx))
    bpy.context.view_layer.update()
    assert len(report)==5
    m['细树连续表皮']=dict(记录=report,障碍复测=recheck(s,m))
    print('绕行实树',[(r['对象'],r['接点漂移'],r['相对坐标指纹'][:9]) for r in report],flush=True)
    return [r['相对坐标指纹'] for r in report]

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    ref=None
    for k in keys:
        _,m,s=load(src,k)
        current=assemble(s,m)
        if ref is not None:assert ref==current
        ref=current
        persist(folder,k,s,m)
