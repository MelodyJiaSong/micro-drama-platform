"""从一个原版触发点读取存档，用本地 SDLPAL 采集器实玩。仅在 c6 专用目录写入。"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HOME = Path(__file__).resolve().parent
CHAR = HOME.parents[1]
DRAMA = CHAR.parents[2]
ROOT = DRAMA.parents[1]
GAME = ROOT / "Pal98"
REC = GAME / "_capture"
CAP = DRAMA / "0_research/game_capture/_internal"
F = CAP / "_internal/field220"
HOME_R = HOME / "replay"
EXE = REC / "pal_rec.exe"
BASE = {
    'beg': CAP/'G002/r01/raw/2.rpg',
    'drink': CAP/'_internal/yu_hang_05_09/2.rpg',
    'teach': CAP/'_internal/s020_s119/ch23/before334.rpg',
    'first': CAP/'_internal/s020_s119/ch23/before363.rpg',
    'canal': F/'wine/before28.rpg',
    'altar': F/'wine/before35.rpg',
    'forest': F/'spider/before7.rpg',
    'warning': F/'mountainhall/before1.rpg',
    'hall': F/'mountainhall/before6.rpg',
    'gift': F/'mountainhall/before23.rpg',
    'trial': F/'winecast/before1.rpg',
    'parting': F/'mountainhall/before25.rpg',
    'sleep': F/'wine/before36.rpg',
    'ask': F/'mountainhall/before10.rpg',
}
sys.path.insert(0, str(REC))
import paldata as pal

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def save(p, obj):
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding='utf8')

def state(text):
    rows = text.splitlines()
    head = next(row for row in rows if row.startswith('@'))
    keys = "steps scene x y direction entering ms money map music palette night battles".split()
    out = dict(zip(keys, map(int, head[1:].split()), strict=True))
    out['party'] = {}
    for s in rows:
        if s.startswith('p'):
            i, level, hp, maxhp, mp, maxmp, *stuff = map(int,s[1:].split())
            out['party'][i] = dict(level=level,hp=hp,maxhp=maxhp,mp=mp,maxmp=maxmp,gear=stuff[:6],skills=stuff[6:])
        if s.startswith('i'):
            it=iter(map(int,s[1:].split()))
            out['items'] = dict(zip(it,it))
    return out

def run(key,folder,inputs):
    if not re.fullmatch('[A-Za-z0-9_-]+',folder):
        raise ValueError(folder)
    if not all(re.fullmatch(r'G[.0123x]+|U\d+(?: \d+)?|M[1347]|A[-\d ]+|C[01]+|K\d+',s) for s in inputs):
        raise ValueError(inputs)
    dest=HOME_R/folder/key
    dest.mkdir(parents=True,exist_ok=False)
    src=BASE[key]
    shutil.copyfile(src,dest/'1.rpg')
    files={p.name:digest(p) for p in GAME.iterdir() if p.is_file() and p.suffix.lower() in ('.mkf','.msg','.dat')}
    inputs=['R','G.....','?',*inputs,'G.....','?','S2','Q']
    keys=('\n'.join(inputs)+'\n').encode('ascii')
    (dest/'inputs.txt').write_bytes(keys)
    started=dt.datetime.now().astimezone()
    indata=dict(start=started.isoformat(),source=src.relative_to(ROOT).as_posix(),save=digest(src),
                engine=EXE.relative_to(ROOT).as_posix(),exe=digest(EXE),data=files,
                game='98 柔情版 · SDLPAL / 1 0 · 原始游戏时钟 · 静音，音乐和音效仅保留事件号',
                inputs=inputs)
    assert digest(dest/'1.rpg')==indata['save']
    save(dest/'receipt.json',indata)
    try:
        for f in files:
            shutil.copyfile(GAME/f,dest/f)
        env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
        cat=subprocess.run([EXE,'1','0'],cwd=dest,input=keys,capture_output=True,env=env,timeout=160,creationflags=subprocess.CREATE_NO_WINDOW)
        (dest/'status.txt').write_bytes(cat.stdout)
        (dest/'device.log').write_bytes(cat.stderr)
        cat.check_returncode()
    finally:
        for f,h in files.items():
            target=dest/f
            if target.exists() and digest(target)==h:
                target.unlink()
    before,after=[state('@'+s) for s in cat.stdout.decode('ascii').split('@')[1:]]
    assert digest(src)==indata['save']==digest(dest/'1.rpg')
    lines=(dest/'events.tsv').read_text(encoding='ascii').splitlines()
    pts=[]
    for row in lines:
        t,step,m,x,y,k,a,b,c,n=row.split()
        if k in {'msg','choice','use','player','battle','result','foemagic','choose','back','mark','stop','save'}:
            label=pal.msgs[int(a)] if k=='msg' else ''
            pts.append(f'{t}\t{n}\t{m}\t{k}\t{a}\t{b}\t{c}\t{label}')
    (dest/'selection.tsv').write_text('\n'.join(pts),encoding='utf8')
    save(dest/'receipt.json',dict(**indata,end=dt.datetime.now().astimezone().isoformat(),pid_of_operator=os.getpid(),initial=before,final=after,
        hashes={k:digest(dest/k) for k in ['events.tsv','frames.dat','inputs.txt','status.txt','1.rpg','2.rpg','selection.tsv']}))
    print(folder,key,[(r['scene'],r['x'],r['y'],r['ms']) for r in (before,after)],
        [sorted(set(v['skills'])-set(before['party'].get(k,{}).get('skills',[]))) for k,v in after['party'].items()],
        [f'{pal.words[i]} {before["items"].get(i,0)}→{after["items"].get(i,0)}' for i in sorted(set(before['items'])|set(after['items'])) if before['items'].get(i)!=after['items'].get(i)],
        len(pts),'·', ''.join(x.split('\t')[-1]for x in pts)[:83],indata['start'], flush=True)
if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('spot',choices=BASE)
    parser.add_argument('batch')
    parser.add_argument('keys',nargs='+')
    args=parser.parse_args()
    run(args.spot,args.batch,args.keys)
