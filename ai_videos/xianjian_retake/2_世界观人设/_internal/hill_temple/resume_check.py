"""恢复时复跑 PAL98 双线并检查原记录、工程、布局、游戏与独立盲审基线。"""
from collections import Counter
from pathlib import Path
import datetime, json, sys
from play import CAP, W, ROOT, read, play, sha, write
from explore import SEEDS
from spatial import NODES, SITES, TITLES, ANG
from edition import REV, master, stage, layout
from blindwalk import Blind, proof, once, stack
sys.path.insert(0,str(ROOT))
from tools import environment_review as er, open_environment as oe
PROOF=W/'evidence'/'resume730'
def replay(k,i):
    folder=W/'game'/f'loop_{k}{i}'
    src=read(folder/'session.json')
    old=read(folder/'walk.json')
    dst=PROOF/f'{k}_{i}'
    stock=W/'game'/'checkpoints'/src['slot']
    assert sha(stock)==src['checkpoint'] and sha(CAP/'pal_rec.exe')==src['game']
    assert [r['seq']for r in old]==src['commands']
    if not (dst/'walk.json').is_file():
        play(dst,stock,src['commands'][1:],'resume730',raw=True)
    new=read(dst/'walk.json')
    session=read(dst/'session.json')
    assert session['operator']=='resume730' and session['commands']==src['commands'] and session['checkpoint']==src['checkpoint']
    assert session['pid'] and session['game']==src['game'] and len(new)==len(old)
    assert all(sha(dst/r['frame'])==r['sha256'] for r in new)
    assert all(sha(folder/r['frame'])==r['sha256'] for r in old)
    diff=[j for j,(a,b)in enumerate(zip(new,old))if a!=b]
    if not (dst/'frames01.png').is_file():stack(dst,new)
    assert not diff,(dst,diff)
    return dict(game=session['game'],pid=session['pid'],at=session['start'],actual=proof(dst/'walk.json'),source=proof(folder/'walk.json'),keys=proof(dst/'session.json'),frames=len(new),matches=len(new)-len(diff),unique=len({(r['map'],r['u'],r['v'])for r in new}))
def check(k):
    s=SITES[k]
    grid=W/'game/sweep'/k/'grid.json'
    bundle=read(grid)
    stock=W/'game/checkpoints'/f'before{SEEDS[k][0]}.rpg'
    assert sha(CAP/'pal_rec.exe')==bundle['pal']and sha(stock)==bundle['sha']
    positions,blocked=er.check_grid(bundle)
    edges=sum((x+1,y)in positions for x,y in positions)+sum((x,y+1)in positions for x,y in positions)
    clearance=stage(k)/'clearance'/(k+'.json')
    mark=read(clearance)
    assert not mark['limit'] and not mark['issues'] and mark['project']==sha(master(k))
    assert all(item['turn'] for item in mark['stations'].values())
    geo=stage(k)/(s+'_walk.json')
    m=read(geo)
    assert (m['layout'],m['project'],m['site'],m['issues'])==(sha(layout(k)),sha(master(k)),s,[])
    row=m[k]
    assert (row['standing'],row['blocked'],row['neighbours'],row['grid'])==(len(positions),len(blocked),edges,sha(grid))
    assert not any(row.get(a)for a in ['hits','missed','gaps','obstructions','floor_issues','narrow'])
    cameras={}
    for angle in ANG:
        path,scene,camera=oe.resolve(ROOT,'xianjian_retake',s,k,angle)
        assert path.resolve()==master(k).resolve() and scene=='Scene' and camera==read(layout(k))[k]['views'][angle]['camera']
        cameras[angle]=camera
    identity={'hill':'hill','temple':'court','shrine_hall':'hall'}[k]
    t=Blind('h08_v2_'+identity)
    sealed=t.verify()
    assert sealed['game']==bundle['pal']
    frames=0
    for item in t.index:
        raw=read(item/'walk.json')
        assert all(sha(item/r['frame'])==r['sha256'] for r in raw)
        assert er.check_walk(W.parents[2],er.File(**proof(item/'walk.json')))
        frames+=len(raw)
    return dict(space=NODES[k],site=s,engineering=proof(master(k)),layout=proof(layout(k)),cameras=cameras,grid=proof(grid),points=len(positions),edges=edges,blocked=len(blocked),traceSteps=len(bundle['trace']),exits=bundle['exits'],walk=proof(geo),measured=proof(clearance),stations=len(mark['stations']),access=list(mark['access']),closest=row['extrema']['minimum'][0],checkpoint=proof(stock),replayed=[replay(k,n) for n in (1,2)],blind=dict(name=t.name,seal=proof(t.lock),visits=len(t.index),frames=frames))
if __name__=='__main__':
    for key in TITLES:
        out=check(key)
        once(PROOF/(key+'.json'),out)
        print('复核',key,out['points'],out['edges'],sum(row['frames']for row in out['replayed']),out['blind']['frames'],flush=True)
