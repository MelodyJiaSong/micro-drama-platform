"""Make reproducible first-person game inspection stops using the measured wall graph."""
from walk import *
from collections import deque
def gen(name,marks,area='shuiyue',reset=False):
    file=w/'game'/f'walkable_{area}.json'; nav=json.loads(file.read_bytes())
    seq=nav['trace'];pos=tuple(seq[0][0]);adj={}
    for a,d,b in seq:
        if a==b:continue
        adj.setdefault(tuple(a),{})[tuple(b)]=d
        adj.setdefault(tuple(b),{})[tuple(a)]=(d+2)%4
    # A depth first traversal does not log common edges after both vertices are visited.
    for a in adj:
        for u,dv in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
            tgt=(a[0]+dv[0],a[1]+dv[1])
            if tgt in adj:adj[a][tgt]=u
    def bfs(a,b):
        todo=deque([(a,'')]);seen={a}
        while todo:
            v,route=todo.popleft()
            for tag,key in adj[v].items():
                if tag==b:return route+str(key)
                if tag not in seen:
                    seen.add(tag); todo.append((tag,route+str(key)))
        raise ValueError(b)
    steps=[]
    for target in marks:
        path=bfs(pos,target)
        steps.append(path);pos=target
    ck=w.parents[2]/nav['checkpoint'];assert hashlib.sha256(ck.read_bytes()).hexdigest()==nav["sha"]
    dest='survey696/'+name
    if not (w/'game'/dest/'walk.json').exists() or reset:
        run(dest,steps,checkpoint=ck,maps=(nav['map'],),warmup=nav['warmup'])
    obs=json.loads((w/'game'/dest/'walk.json').read_bytes())
    assert [(v['u'],v['v'])for v in obs[1:]]==marks
    return steps
if __name__=='__main__':
 for label,items in [
     ('sanctum',[(99,57),(96,56),(95,56),(97,55),(97,52),(97,48),(96,47),(95,45),(96,43),(100,44),(103,51),(104,54),(105,52),(100,52)]),
     ('medicine',[(103,45),(103,40),(103,34),(103,31),(103,25),(103,23),(99,23),(96,23),(94,25),(99,25),(105,25),(109,23),(110,26),(108,30)]),
     ('lotusroom',[(122,43),(122,36),(122,31),(123,29),(126,29),(125,24),(125,22),(120,22),(115,22),(115,27),(115,30),(114,33)]),
     ('sidebed',[(122,42),(122,36),(122,30),(115,30),(114,34),(113,36),(111,37),(109,37),(108,38),(112,39),(116,39),(116,36)])]:
    try:gen(label,items)
    except Exception as e:print(label,e)

