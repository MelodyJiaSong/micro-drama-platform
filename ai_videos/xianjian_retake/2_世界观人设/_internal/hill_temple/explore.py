"""实按四方向，逐格取回 PAL 返回值。静态格只用于事后差集，不代替移动。"""
from play import *
from collections import deque
import numpy as np
import time
SEEDS={'hill':(332,7,4),'temple':(333,8,5),'shrine_hall':(335,12,19)}
def co(r):
    pos=(r['u'],r['v'])
    assert tuple(map(int,pos))==pos
    return tuple(map(int,pos))
def add(pos,k):
    u,v=pos;a,b=DIRS[k]
    return u+a,v+b
def go(start,end,seen):
    if start==end:return ''
    q=deque([(start,'')]);done={start}
    while q:
        p,path=q.popleft()
        for k in range(4):
            x=add(p,k)
            if x in done or x not in seen: continue
            if x==end:return path+str(k)
            done.add(x);q.append((x,path+str(k)))
    raise ValueError((start,end))
def mask(res):
    mat=np.load(CAP/f'walk/{res}.npy')
    return {(int(x+y+h),int(y-x)) for y,x,h in zip(*np.where((mat&8192)==0))}
def explore(card):
    num,scene,res = SEEDS[card]
    out=W/'game/sweep'/card;out.mkdir(exist_ok=True,parents=True)
    if (out/'grid.json').exists():
        return
    started=time.perf_counter()
    with Game(num) as game:
        def initial():
            r=game.call('R\nG....')
            assert r['map']==scene and r['resource']==res
            return co(r)
        start=initial()
        seen={start}; trace=[]; blocked=set(); exits=[]; warp=set();backups=[]
        def restore(at):
            way=go(start,at,seen)
            game.reset()
            assert initial()==start
            for j in range(0,len(way),32):
                rr=game.call('G'+way[j:j+32]+'....')
            assert not way or (rr['map']==scene and co(rr)==at),(way,at,rr)
            backups.append([len(trace),at,way])
        def move(pos,key):
            dest=add(pos,key)
            r=game.call('G'+str(key)+'....')
            if r['map']!=scene or co(r) not in (dest,pos):
                exits.append([pos,key,r['map'],co(r)])
                warp.add(dest)
                print('transition',card,exits[-1],len(seen),flush=True)
                restore(pos)
                return False
            final=co(r)
            trace.append([pos,key,final])
            if final==pos:
                assert dest not in seen,(pos,dest,len(seen))
                blocked.add(dest)
                return False
            return True
        step=[(start,0,None)]
        while step:
            pos,key,back=step[-1]
            if key==4:
                step.pop()
                if back is not None:
                    assert move(pos,back)
                continue
            step[-1]=(pos,key+1,back)
            dest=add(pos,key)
            if dest in seen or dest in blocked or dest in warp:continue
            if not move(pos,key):continue
            seen.add(dest)
            if len(seen)%250==0:
                print(card,len(seen),len(blocked),dest,round(time.perf_counter()-started,1),flush=True)
                write(out/'_build/partial.json',dict(seen=sorted(seen),blocked=sorted(blocked),exits=exits,step=step,trace=trace))
            step.append((dest,0,(key+2)%4))
        static=mask(res)
        grid=dict(map=scene,resource=res,checkpoint=game.slot.relative_to(D).as_posix(),sha=sha(game.slot),warmup=[],seen=sorted(seen),blocked=sorted(blocked),trace=trace,exits=exits,
                  reset=backups,staticMap=sha(CAP/f'walk/{res}.npy'),mobileObstacle=sorted(blocked&static),outside=sorted(seen-static),pal=sha(CAP/'pal_rec.exe'))
        sys.path.insert(0,str(ROOT))
        from tools.environment_review import check_grid
        if check_grid(readback:=json.loads(json.dumps(grid)))!=(seen,blocked):raise RuntimeError('grid')
        write(out/'grid.json',grid)
        print(card,len(seen),len(trace),len(blocked),'exits',len(exits),'ends',[(min(a),max(a))for a in zip(*seen)],'objects',grid['mobileObstacle'][:20],'off',len(grid['outside']),flush=True)

def tour(card,name,marks,slot=None,extra=()):
    slot=slot or SEEDS[card][0]
    grid=read(W/'game/sweep'/card/'grid.json');seen=set(map(tuple,grid['seen']))
    with Game(slot) as game:
        prev=co(game.call('R\nG....'))
    commands=[]
    for pt in marks:
        q=go(prev,pt,seen)
        if q:commands.append(q)
        prev=pt
    rr=play(W/'game'/name,slot,commands+list(extra))
    return [co(a) for a in rr]
if __name__=='__main__':
    for card in sys.argv[1:]:explore(card)
