"""作者按四边连续退格，记录方石与草坡分界。仅本组临时存档。"""
from blindwalk import go,stack,play,proof,read,W,once
from spatial import load_grid
def run():
    seen=set(map(tuple,load_grid('temple')['seen']))
    ref=W/'game/loop_temple1'
    p=tuple(read(ref/'walk.json')[0][q]for q in ('u','v'))
    dst=W/'evidence/resume730/stone'
    slot=W/'game/checkpoints'/read(ref/'session.json')['slot']
    points=[(77,12),(77,13),(77,14),(83,13),(84,13),(85,13),
        (83,8),(84,8),(85,8),(83,5),(84,4),(84,3),
        (76,5),(76,4),(76,3),(70,5),(69,4),(68,3),
        (70,8),(69,8),(68,8),(70,12),(69,13),(68,14)]
    keys=[]
    for point in points:
        keys.append(go(p,point,seen))
        p=point
    if not (dst/'walk.json').is_file():
        play(dst,slot,keys,author='resume730')
    rows=read(dst/'walk.json')
    assert all(r['map']==8 for r in rows) and [(q['u'],q['v'])for q in rows[1:]]==points
    assert all(proof(dst/r['frame'])['sha256']==r['sha256']for r in rows)
    stack(dst,rows)
    print('实机围台复走',len(rows),'帧，进程',read(dst/'session.json')['pid'])
if __name__=='__main__':run()
