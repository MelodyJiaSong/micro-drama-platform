from pathlib import Path
import sys,os,json,shutil,hashlib
w=Path(__file__).resolve().parent
root=w.parents[5]
play=w.parents[3]/'0_research/game_capture/_internal/_internal/arc10_scout'
src=play.parent/'s020_s119'
sys.path.insert(0,str(root/'Pal98/_capture'))
from quest import Quest,readpic,describe,sha,summarize
def start(index,label,cmds):
    snap=src/('ch23' if index<440 else 'ch24' if index<638 else 'ch25')/f'before{index}.rpg'
    run=play/label
    run.mkdir(exist_ok=False,parents=True)
    for f in (root/'Pal98/_capture/run').iterdir():
        if f.suffix.lower() in ('.mkf','.msg') or f.name.lower()=='word.dat':shutil.copyfile(f,run/f.name)
    shutil.copyfile(snap,run/'1.rpg')
    log=dict(source=str(snap.relative_to(root)),sha=sha(snap),moves=[],pages=[])
    q=Quest(run,1,True)
    try:
        q.send('G.',echo=True)
        q.clean()
        print(q.head())
        for t in cmds:
            delta=q.run(t)
            desc=summarize(delta,900)
            log['moves'].append([t,q.head(),desc,q.f])
            print(t,q.head(),desc)
        q.send('P')
        readpic(run).resize((640,400),0).save(run/'end.png')
        print(' '.join(describe(v,16) for v in q.e.values() if v[4] and v[6] and v[3]>0)[:1650])
    finally:
        log['inputs']=q.moves
        q.close()
        log['events']=sha(run/'events.tsv')
        (run/'record.json').write_text(json.dumps(log,ensure_ascii=False,indent=1),encoding='utf8')
        assert sha(snap)==log['sha']
        for f in (root/'Pal98/_capture/run').iterdir():
            if (f.suffix.lower() in ('.mkf','.msg') or f.name.lower()=='word.dat') and sha(f)==sha(run/f.name):(run/f.name).unlink()
if __name__=='__main__':start(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
