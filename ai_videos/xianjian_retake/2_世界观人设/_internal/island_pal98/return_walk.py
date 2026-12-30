"""复核存档与实际连通性。两次分别按相反的方向优先级遍历，不修改先前的调查。"""
from survey import Play,dirs,sha,dump,root,drama,game
import sys,json
from collections import deque

def read(f):
    return json.loads(f.read_bytes())

def walk(area,round_no):
    base=root/'traversal'/area
    data=read(base/'survey.json')
    folder=root/'returns'/area/str(round_no)
    receipt=folder/'replay.json'
    if receipt.exists():
        prev=read(receipt)
        assert prev['survey']==sha(base/'survey.json') and prev['play']==sha(folder/'play.json')
        return
    save=drama/data['checkpoint']
    assert sha(save)==data['sha'] and sha(game/'pal_rec.exe')==data['engine']
    samples=read(base/'play.json')
    graph={(tuple(p),key):tuple(q) for p,key,q in data['trace'] if p!=q}
    ordering=[(3,2,1,0),(1,0,3,2)][round_no-1]
    if folder.exists():
        if area!='sanctuary_stable': raise FileExistsError(folder)
        folder=root/'returns'/area/(str(round_no)+'_entry')
        receipt=folder/'replay.json'
        if receipt.exists():
            prev=read(receipt)
            assert prev['survey']==sha(base/'survey.json') and prev['play']==sha(folder/'play.json')
            return
        if folder.exists(): raise FileExistsError(folder)
    player=Play(save,folder)
    try:
        m,first=player.act(samples['actions'][0]['cmd'],True)
        assert m==data['map'] and first==tuple(data['trace'][0][0]),(area,m,first)
        visited={first}
        if area=='sanctuary_stable':
            # 出生点的头两步有单向边。先核对门口支路，再按有向图走，不假造反向通路。
            here=first
            for a,key,b in data['trace'][:5]:
                assert here==tuple(a)
                mid,here=player.act('G'+str(key)+'....',True)
                assert mid==m and here==tuple(b)
                visited.add(here)
            while len(visited)<len(data['seen']):
                queue=deque([(here,[])])
                discovered={here}
                while queue:
                    step,route=queue.popleft()
                    if step not in visited:break
                    for key in ordering:
                        nb=graph.get((step,key))
                        if nb is None or nb in discovered:continue
                        discovered.add(nb)
                        queue.append((nb,route+[(key,nb)]))
                else:raise ValueError(('不可达',set(map(tuple,data['seen']))-visited))
                for key,goal in route:
                    mid,here=player.act('G'+str(key)+'....',len(player.log)%28==0)
                    assert mid==m and here==goal,(mid,here,goal)
                    visited.add(here)
            stack=[]
        else:
            stack=[(first,None)]
        while stack:
            here,entered=stack[-1]
            for key in ordering:
                goal=graph.get((here,key))
                if goal is None or goal in visited:
                    continue
                assert graph[goal,(key+2)%4]==here
                stack.append((goal,key))
                break
            else:
                stack.pop()
                if not stack: break
                key=(entered+2)%4
                goal=stack[-1][0]
            sample=len(player.log)%max(2,len(data['seen'])//21)==0 or goal in {(80,11),(87,17),(55,12),(89,25),(71,-23),(115,42),(123,53)}
            mid,pt=player.act('G'+str(key)+'....',sample)
            assert (mid,pt)==(m,goal),(here,key,pt,goal)
            visited.add(pt)
        player.act('G....',True)
    finally:
        player.close()
    assert visited==set(map(tuple,data['seen']))
    summary=dict(map=m,save=data['checkpoint'],survey=sha(base/'survey.json'),play=sha(folder/'play.json'),
                 engine=sha(game/'pal_rec.exe'),order=ordering,visited=len(visited),moves=len(player.log)-2,
                 frames=sum('frame'in r for r in player.log))
    dump(receipt,summary)
    print(area,round_no,m,summary['visited'],summary['moves'],summary['frames'],flush=True)

if __name__=='__main__':
    failed=[]
    for name in sys.argv[1:] or [p.parent.name for p in sorted((root/'traversal').glob('*/survey.json'))]:
        for turn in (1,2):
            try:
                walk(name,turn)
            except Exception as exc:
                print(name,turn,repr(exc),flush=True)
                failed.append([name,turn])
    if failed: raise RuntimeError(failed)
