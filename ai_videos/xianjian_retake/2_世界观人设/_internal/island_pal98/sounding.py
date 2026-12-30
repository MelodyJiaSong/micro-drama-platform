"""只使用 19 图实走点测抬桩状态，18 图接驳另属两个未抬桩工程。"""
import os,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
import grid18 as net
from collections import Counter
D=Path(__file__).resolve().parent

def canal():
    path=D/'game/lotus248/grid.json'
    raw=json.loads(path.read_bytes())
    survey=net.evidence('open248')
    assert raw['complete'] and raw['map']==19 and survey['map']==19
    pts={tuple(map(int,q)) for q in raw['reachable']}
    assert pts=={tuple(map(int,q))for q in survey['seen']}=={tuple(map(int,q))for q in net.evidence('canal')['seen']}
    assert len(pts)==141
    grid=net.pixels(25)
    assert all(grid[q][-1]for q in pts)
    paths=sorted((p,q)for p in pts for q in ((p[0]+1,p[1]),(p[0],p[1]+1))if q in pts)
    leaves=sorted(p for p in pts if net.fixed(p)==''and (p[0]!=89 or p[1]>22 or p[1]<-22))
    assert {p for e in paths for p in e}==pts and len(paths)==183
    return dict(map=19,grid=25,proof=hashlib.sha256(path.read_bytes()).hexdigest(),
                cell=sorted(pts),step=paths,leaves=leaves,exit=raw['changes'],ferryTransitions=0)
def survey19(sc):
    from coasttest import plot,follow,place
    ref=canal()
    assert json.loads(json.dumps(ref))==sc['十九图落点']
    assert not sc['maze']['jumps']
    assert {tuple(p)for p in sc['maze']['routes']['open248']}==set(ref['cell'])
    yield '开路全域',[(plot(a,19),plot(b,19))for a,b in ref['step']],.033,.218
    yield '开路逐格',[(plot(a,19),plot(a,19))for a in ref['cell']],.034,.218
    yield '升柱',follow([place(19,89,v)for v in range(24,-26,-1)]),.035,.218
def stage19(s,m):
    # 实机承台保留 93,26 的东侧落点。不可复用 18 图的橙色接驳或跳转。
    from shoals import remove,objects,title,put,getcol
    ref=canal()
    Grid=net.pixels(25)
    assert Grid[71,-17]==(64,0,False)
    m['十九图落点']=ref
    withdraw=[o for o in objects(s,'maze.cache')]
    assert any(title(o)=='木匣'for o in withdraw)
    m['cache']={'cell':[71,-17],'map':19,'grid':list(Grid[71,-17]),'visible':False,'evidence':'图块25在此格无柱无上层且不可达。旧图6上层为6。原档238的宝箱留在18图，不将其移到新路。'}
    geos=m['maze']
    geos['routes']={'open248':ref['cell']}
    geos['edges']=ref['step']
    geos['jumps']=[]
    removeq=set()
    swap=set();inner=set()
    greens=[o for o in objects(s,'maze.green') if title(o)=='浮行叶']
    mat=greens[6].active_material
    where=greens[0].users_collection[0]
    for o in objects(s,'maze.green')+objects(s,'maze.ferry'):
        if title(o)not in ('浮行叶','接驳赭叶'):continue
        q=tuple(o['cell'])
        if Grid[q][:2]==(24,24):
            withdraw.append(o);removeq.add(q)
        elif q in ((86,26),(93,26)):
            o.name='浮行叶';o['part']='maze.green'
            if o.name not in where.objects:where.objects.link(o)
            for c in list(o.users_collection):
                if c!=where:c.objects.unlink(o)
            put(o,mat)
            for p in o.data.vertices:
                p.co.x*=.793 if q==(93,26)else .813
                p.co.y*=.805
            o.data.update()
            swap.add(q)
        if abs(q[0]-89)==1 and -23<=q[1]<=23 and q not in removeq:
            # 新升起的石冠宽 636 毫米。保留旧场景中央落脚，贴桩侧叶缘向外卷。
            if o.data.users>1:o.data=o.data.copy()
            sign=89-q[0]
            edge=max(p.co.x*sign for p in o.data.vertices)
            if edge>.277:
                for p in o.data.vertices:
                    if p.co.x*sign>.133:
                        h=(p.co.x*sign-.133)/(edge-.133)
                        p.co.x=sign*(.133+.144*h)
                        p.co.z+=.016*h*h
                o.data.update()
                inner.add(q)
        if '渡点'in o:del o['渡点']
    assert swap=={(86,26),(93,26)} and {(90,21),(90,22)}<=removeq
    assert removeq.isdisjoint(set(ref['cell']))
    remove(withdraw)
    geos['photoCells']=[p for p in geos['photoCells']if tuple(p[0])not in removeq]
    geos['locations']=[[x,y,'green'if(x,y)in swap else t]for x,y,t in geos['locations']if(x,y)not in removeq]
    m['撤渡']={'withdrawn':sorted(removeq),'innerRims':sorted(inner),'smallLeaves':sorted(swap),'cache':False,
        'basis':'第22章248档，四方台西侧上方可见小叶、东侧下方小叶；北侧接连续石顶，不再过渡到叶。底图保留的水草与离路的枯叶只作静景。'}
    if 'arrays_cache'in s.objects:
        cam=s.objects['arrays_cache']
        cam['本态用途']='复核退去的木匣，所对为无柱水面。'
    print('已撤接驳及木匣',m['撤渡'],flush=True)
def test19(s,m):
    from shoals import objects,title,surface,world
    assert not objects(s,'maze.cache')
    poles=[o for o in objects(s,'maze.pillar') if title(o)=='升柱']
    assert len(poles)==45
    records=[]
    for o in objects(s,'maze.ferry')+objects(s,'maze.green'):
        if title(o)not in ('浮行叶','接驳赭叶'):continue
        q=tuple(o['cell'])
        if title(o)=='接驳赭叶':assert q not in [(86,26),(93,26),(90,21)]
        assert q not in ((90,21),(90,22))
        if 87<=q[0]<=91 and -24<=q[1]<=23:records.append(o)
    near=[o for o in objects(s,'maze.pillar')if title(o)in('水蚀白顶','柱冠承台','升柱')and -34.4<sum(p.x for p in world(o))/8<-34.16 and -95.9<sum(p.y for p in world(o))/8<-66.5]
    assert len(near)>=135,len(near)
    overlaps=surface(near).overlap(surface(records))if records else []
    assert not overlaps,overlaps[:10]
    return dict(removed=m['撤渡'],routes=len(m['十九图落点']['step']),cacheParts=0,lids=len(poles),tops=len(near),adjacent=len(records),intersections=len(overlaps))
if __name__=='__main__':
    a=canal();print('图19',len(a['cell']),len(a['step']),len(a['leaves']))
