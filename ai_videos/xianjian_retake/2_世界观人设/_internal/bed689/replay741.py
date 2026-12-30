"""续作时由作者重走客栈。隔离进程、存档和画面，保存实际按键与走位结果。"""
from pathlib import Path
import hashlib, json, sys
from collections import deque

B = Path(__file__).resolve().parent
D = B.parents[2]
R = B.parent/'yuhang741'
R.mkdir(exist_ok=True)
(R/'game').mkdir(exist_ok=True)
sys.path.insert(0, str(B))
import walk, scout690
walk.w = scout690.w = R

def read(f):
    return json.loads(f.read_bytes())

def sha(f):
    with f.open('rb') as s:
        return hashlib.file_digest(s,'sha256').hexdigest()

def plan(data, reverse):
    seen = set(tuple(p) for p in data['seen'])
    start = tuple(data['trace'][0][0])
    pos = start
    corners = [(1,1),(-1,0),(1,-1),(-1,1),(0,-1),(1,0),(-1,-1),(0,1)]
    dests = [max(sorted(seen),key=lambda p:p[0]*dx+p[1]*dy) for dx,dy in corners]
    gates = [a for a in data['exits'] if a[0] in data['seen']]
    if reverse:
        dests.reverse()
    gate = gates[-1 if reverse else 0] if gates else None
    dests += [start]
    if gate:
        dests.append(tuple(gate[0]))
    path,expected = [],[]
    for dest in dests:
        if pos==dest:
            continue
        todo = deque([(pos,'')])
        reached = {pos}
        while todo:
            xy,keys = todo.popleft()
            if xy==dest:
                break
            for i,(dx,dy) in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
                p = xy[0]+dx,xy[1]+dy
                if p not in seen or p in reached:
                    continue
                todo.append((p,keys+str(i)))
                reached.add(p)
        else:
            raise ValueError(dest)
        while keys:
            seq,keys = keys[:6],keys[6:]
            for i in seq:
                dx,dy = [(0,1),(-1,0),(0,-1),(1,0)][int(i)]
                pos = pos[0]+dx,pos[1]+dy
            path.append(seq)
            expected.append([data['map'],*pos])
        assert pos==dest
    if gate:
        path.append(str(gate[1]))
        expected.append([gate[2],*gate[3]])
    return path,expected

def repeat(key,seed,actions,warm,expected):
    log=R/'game'/key/'walk.json'
    if not log.exists():
        walk.run(key,actions,checkpoint=seed,maps=(2,3,4,5,10),warmup=warm)
    frames=read(log)
    for t in frames:
        assert sha(log.parent/t['frame'])==t['sha256']
    xy=[[r['map'],r['u'],r['v']] for r in frames]
    if expected is not None:
        assert xy[1:]==expected,(key,[(i,a,b)for i,(a,b)in enumerate(zip(xy[1:],expected))if a!=b][:4],len(xy),len(expected))
    return dict(route=key,sha256=sha(log),frames=len(frames),input=actions,warmup=warm,first=xy[0],last=xy[-1])

def one(name):
    old = B/'game'/('walkable_'+name+'.json')
    if name in ('bed','store'):
        old=B/'interiors729/game'/('walkable_'+('hero' if name=='bed' else name)+'.json')
    guide = read(old)
    seed = D/guide['checkpoint']
    assert sha(seed)==guide['sha']
    scan = R/'game'/('walkable_'+name+'.json')
    if not scan.exists():
        clip = (lambda xy:81<=xy[0]<=108 and 14<=xy[1]<=34) if name=='inn' else None
        scout690.sweep(name,seed,guide['warmup'],guide['map'],tuple(guide['trace'][0][0]),clip)
    live=read(scan)
    assert live['sha']==sha(seed) and live['map']==guide['map']
    diff=set(map(tuple,guide['seen']))-set(map(tuple,live['seen']))
    if name!='inn':
        assert not diff and live['seen']==guide['seen']
    routes=[]
    for index in [0,1]:
        presses,expected = plan(live,index)
        routes.append(repeat(name+str(index+1),seed,presses,guide['warmup'],expected))
    if name=='inn':
        for tag,presses in [('east',['00000','333333','33333','0000','333','333','333','333','333','333','333']),('south',['0'*16,'3'*7,'0000','0','0','0','00','000','000','000','222','222','222','222','222']),('enter',['2','2','0','0','0','2','2','0','0','0'])]:
            routes.append(repeat(tag,seed,presses,[],None))
    assert sha(seed)==guide['sha']
    return dict(checkpoint=guide['checkpoint'],sha=guide['sha'],scene=live['map'],walk=sha(scan),cells=len(live['seen']),blocks=len(live['blocked']),exits=live['exits'],oldOutside=sorted(diff),routes=routes)

if __name__=='__main__':
    records={}
    for key in (sys.argv[1:] or ('hall','kitchen','sickbed','loft','west','middle','bed','store','inn')):
        row=one(key)
        records[key]=row
        output=R/(key+'.json')
        report=dict(actor='作者复玩',source=sha(Path(__file__)),recorder=sha(walk.p/'pal_rec.exe'),tools={name:sha(B/name)for name in ['walk.py','scout690.py']},result=row)
        if output.exists():
            assert read(output)==report
        else:
            output.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
        print('REPLAY',key,row['cells'],len(row['exits']),sum(d['frames']for d in row['routes']),flush=True)
