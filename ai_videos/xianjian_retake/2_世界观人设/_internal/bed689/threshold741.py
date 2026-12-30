"""在隔离的原版游戏中复测东缘 32 格、门内外与两层机关，不改正式存档。"""
from replay741 import B, D, R, read, sha, repeat, plan, walk, scout690
from pathlib import Path
import re,json
seed=D/read(R/'inn.json')['result']['checkpoint']
scan=R/'game/walkable_gateway.json'
if not scan.exists():
    scout690.sweep('gateway',seed,[],5,(95,17),lambda xy:81<=xy[0]<=112 and 14<=xy[1]<=35)
data=read(scan)
prior=read(R/'game/walkable_inn.json')
known=set(map(tuple,read(B/'game/walkable_inn.json')['seen']))
first=set(map(tuple,prior['seen']))
second=set(map(tuple,data['seen']))
assert not (known-(first|second)) and not ((known-first)-second)
# (94,28) 初扫可走，扩大搜索时受阻。分别保留两趟原始轨迹，不能视作永久阻挡或稳定落脚点。
variable=sorted(first & set(map(tuple,data['blocked'])))
moves,hops=plan(data,1)
route=repeat('gateway',seed,moves,[],hops)
original=read(B/'game/hatch695/walk.json')
controls=[entry['seq'] for entry in original]
assert all(re.fullmatch(r'(R|G[.0-3x]+|![0-9]{1,4})',s) for row in controls for s in row.splitlines())
log=R/'game/lid/walk.json'
if not log.exists():
    walk.run('lid',controls,slot=0,maps=(2,))
current=read(log)
assert len(original)==len(current)
for a,b in zip(original,current):
    assert (a['map'],a['u'],a['v'])==(b['map'],b['u'],b['v'])
    assert sha(log.parent/b['frame'])==b['sha256']
different=[i for i,(a,b) in enumerate(zip(original,current)) if a['sha256']!=b['sha256']]
assert len({current[i]['sha256']for i in [0,3,20]})==3
inside=D/read(R/'store.json')['result']['checkpoint']
routes=[]
for i,actions in enumerate([['22222','22222','1','2','2','2','0','0'],['22222','22222','2','1','0','0','0']]):
    routes.append(repeat('stack'+str(i+1),inside,actions,['333333333','2'],None))
assert sha(seed)==data['sha'] and sha(inside)==read(R/'store.json')['result']['sha']
result=dict(program=sha(Path(__file__)),recorder=sha(walk.p/'pal_rec.exe'),edge=sha(scan),first=sha(R/'game/walkable_inn.json'),cells=len(data['seen']),union=len(first|second),variable=variable,recovered=len((known-first)&second),outsideOld=len(known-(first|second)),trace=route,lid=sha(log),original=sha(B/'game/hatch695/walk.json'),imageDifferences=different,stack=routes)
proof=R/'game/thresholds.json'
if proof.exists():assert read(proof)==result
else:proof.write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
print('THRESHOLDS',result['cells'],len(current),different,[(j['first'],j['last']) for j in routes])
