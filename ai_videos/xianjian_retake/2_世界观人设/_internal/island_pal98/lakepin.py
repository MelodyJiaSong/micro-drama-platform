"""泉室入墙铜挂、荷叶吃水、临设药架净距。主房与借药布置在同一米制标尺复查。"""
import sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from trusswork import dowel,refresh,finish
from niche import objects,centre
from retinue import actual
from wallfoot import bounds
from mathutils import Vector as V
import bpy
def named(s,part,stem):
    return sorted([o for o in objects(s,part) if o.name.split('.')[0]==stem],key=lambda q:q.name)
def pads(s,m,adjust=False):
    leaves=named(s,'clearwell.water','浮叶')
    assert len(leaves)==5
    hubs=[V((x,y,.137)) for x,y,r in m['花位']['pads']]
    veins={a.name:[]for a in leaves};drops={a.name:[]for a in leaves}
    for tag,target in [('浮叶脉',veins),('浮叶水珠',drops)]:
        for o in named(s,'clearwell.water',tag):
            c=centre(o)
            j=min(range(5),key=lambda i:(hubs[i]-c).length)
            target[leaves[j].name].append(o)
    water=actual([s.objects['水光']])[1]
    results=[]
    for i,ob in enumerate(leaves):
        coords,bv,_=actual([ob])
        h=hubs[i];a=ob.name
        assert len(veins[a])==19 and len(drops[a])==9
        samples=[]
        for p in coords:
            q=water.ray_cast((p.x,p.y,.41),(0.,0.,-1.),.41)[0]
            if q is None:continue
            samples.append(p.z-q.z)
        assert len(samples)>2199,(a,len(samples))
        if adjust:
            shift=-min(samples)-.00138
            assert -.014<shift<-.0011,(a,shift)
            for o in [ob]+veins[a]+drops[a]:
                mat=o.matrix_world.copy();mat.translation.z+=shift;o.matrix_world=mat
            continue
        overlaps=water.overlap(bv)
        assert overlaps and -.00145<min(samples)<-.00132 and max(samples)>.004,(a,min(samples),max(samples))
        results.append(dict(叶=a,平面=list(h.xy),叶脉=len(veins[a]),露珠=len(drops[a]),高差=[min(samples),max(samples)],实面接水=len(overlaps),采样=len(samples)))
    if adjust:
        refresh()
        return pads(s,m)
    print('五叶接水',[(r['叶'],r['实面接水'],round(r['高差'][0],6))for r in results],flush=True)
    return results
def fittings(s,m,k,adjust=False):
    # 取镜背向石壁的实际三角形命中点，三支由压片、颈和膨头组成的一体铸件均嵌入铜背及实体墙。
    src=s.objects['暗铜面']
    axis=V(m['清泉镜']['normal'])
    c=V(m['清泉镜']['center'])
    corner=k=='shuiyue_cut'
    assert (axis.y>0)==corner
    wall=s.objects['池南石壁.001'if corner else '池后石壁']
    plate=actual([src])[1]
    masonry=actual([wall])[1]
    if adjust:
        mt=finish('背挂 · 熏铜',['311D0F','593117','8A5C32','B99868'],5.6,212,.000182,(.362,.627),metal=.74)
        for i,(x,z)in enumerate([(-.139,.121),(.139,.121),(0.,-.177)]):
            p=c+V((x,0.,z))-axis*.048
            a=plate.ray_cast(p,axis,.163)[0];b=masonry.ray_cast(p,-axis,.194)[0]
            assert a is not None and b is not None,(i,p,a,b)
            dowel(src,'铜镜 · 入墙三爪',mt,a+axis*.0024,b-axis*.0093,
                  [(0.,.021),(.038,.028),(.092,.028),(.149,.022),(.219,.0092),(.688,.0092),(.733,.012),(.769,.023),(.811,.024),(.916,.024),(.941,.016),(1.,.016)],48)
        refresh()
    out=[]
    for o in named(s,'clearwell.mirror','铜镜 · 入墙三爪'):
        _,tree,_=actual([o])
        a=len(tree.overlap(plate));b=len(tree.overlap(masonry))
        assert a and b,(o.name,a,b)
        out.append(dict(组件=o.name,镜背交面=a,墙身交面=b,承重墙=wall.name,范围=bounds(o)))
    assert len(out)==3 and (centre(src)-c).length<.0016
    print('镜座',k,[(r['镜背交面'],r['墙身交面'])for r in out],flush=True)
    return out
def movable(s,adjust=False):
    tag='clearwell.temporary'
    bottles=named(s,tag,'白玉药瓶')
    if not bottles:return []
    collars=named(s,tag,'细釉圈');caps=named(s,tag,'木塞')
    assert len(bottles)==len(collars)==len(caps)==30
    if adjust:
        # 整列前推七毫米，维持各排间距及塞、釉圈的相对关系。
        for o in bottles+caps+collars:
            mat=o.matrix_world.copy();mat.translation.y-=.007;o.matrix_world=mat
        refresh()
    deck=named(s,tag,'临设药板')
    _,walls,names=actual(objects(s,'clearwell.walls'))
    used=set();rows=[]
    for o in bottles:
        bb=bounds(o);x,y,z=centre(o)
        plank=min(deck,key=lambda item:(centre(item)-V((x,y,bb[4]))).length)
        a,b,c,d,l,h=bounds(plank)
        assert abs(bb[4]-h)<.00048 and min(bb[0]-a,b-bb[1],bb[2]-c,d-bb[3])>.005,(o.name,bb,plank.name,bounds(plank))
        cap=min(caps,key=lambda p:(centre(p)-V((x,y,bb[5]))).length)
        ring=min(collars,key=lambda p:(centre(p)-V((x,y,bb[4]))).length)
        for p in [cap,ring]:
            assert (centre(p).xy-V((x,y))).length<.00051 and p not in used
            used.add(p)
        vertices,bv,_=actual([o,cap,ring])
        assert not bv.overlap(walls),o.name
        candidates=[walls.find_nearest(point)[2:] for point in vertices]
        face,gap=min(candidates,key=lambda t:t[1])
        assert gap>.002,(o.name,names[face],gap)
        rows.append(dict(药瓶=o.name,瓶塞=cap.name,釉圈=ring.name,板=plank.name,瓶底到板=bb[4]-h,近墙=names[face],净距=gap))
    print('瓶列净距',len(rows),min(r['净距']for r in rows),flush=True)
    return rows
def recheck(s,m,k):
    return dict(挂接=fittings(s,m,k),叶位=pads(s,m),瓶架=movable(s))
def fit(s,m,k):
    m['泉室接触']=dict(挂接=fittings(s,m,k,True),叶位=pads(s,m,True),瓶架=movable(s,True))
    s['泉室铜扣']='沿镜面法向背后入墙三爪，五叶按各自波面入水，叶脉和露珠随动。'
if __name__=='__main__':
    v,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(v,k)
        if not m.get('殿内方位验收'):
            from lantern import upgrade
            upgrade(s,m,k)
        fit(s,m,k)
        persist(folder,k,s,m)
