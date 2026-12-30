"""Index local video only. No audio, subtitles, story metadata or uploads."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import av

BASE = Path(__file__).resolve().parent
CACHE = BASE.parents[3] / '.cache' / 'public_assets' / 'lotr'
DEFAULT = Path(r'C:\指环王1－3合集')


def identify(path: Path) -> str:
    match = re.search(r'魔戒(\d).*?CD(\d+)', path.name, re.I)
    if not match:
        raise ValueError(path.name)
    return 'F' + match[1] + 'D' + match[2]


def files(root: Path) -> dict[str, Path]:
    source = list(root.glob('*.rmvb'))
    paths = {identify(p): p for p in sorted(source)}
    if len(paths) != len(source) or set(paths) != {
        f'F{i}D{j}' for i,n in enumerate((4,4,6),1) for j in range(1,n+1)
    }:
        raise ValueError(f'Check duplicates and split count in {root}: {list(paths)}')
    return paths


def digest(path: Path) -> str:
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    temp.replace(path)


def probe(item: tuple[str,Path]) -> dict:
    key, path = item
    with av.open(str(path), metadata_errors='replace') as video:
        s = video.streams.video[0]
        data = dict(id=key,filename=path.name,size=path.stat().st_size,sha256=digest(path),
                    codec=s.name,width=s.width,height=s.height,time_base=str(s.time_base),
                    duration_ms=video.duration//1000,first_pts_ms=round(next(video.decode(video=0)).time*1000))
    print(key, data['width'],data['height'],data['duration_ms'],flush=True)
    return data


def sheets(pair: tuple[Path,dict]) -> None:
    path, info = pair
    key = info['id']
    out = CACHE / key
    out.mkdir(parents=True,exist_ok=True)
    check = out / 'complete.json'
    if check.exists() and json.loads(check.read_text())['sha256']==info['sha256']:
        print(key, 'already scanned', flush=True)
        return
    args = ['ffmpeg','-loglevel','error','-nostdin','-threads','2','-i',str(path),
            '-filter_complex_threads','1','-filter_complex',
            "[0:v:0]split=2[p][q];"+';'.join(
             f"[{tag}]fps=fps=1/{period}:round=up,scale={width}:-2:flags=area,"
             "drawtext=fontfile=arial.ttf:text='%{eif\\:n*"+str(period)+"\\:d}':"
             "fontcolor=white:fontsize=13:box=1:boxcolor=black@0.70:x=2:y=2,"
             f"tile={grid}:padding=1:color=black[{tag}out]"
             for tag,period,width,grid in [('p',18,188,'9x10'),('q',3,212,'8x10')])]
    for tag in ('p','q'):
        args.extend(['-map',f'[{tag}out]','-an','-sn','-q:v','3','-threads','1',
                     '-y',str(out/f'{tag}%03d.jpg')])
    log = out/'decode.log'
    with log.open('w',encoding='utf8') as f:
        proc = subprocess.run(args, cwd='C:/Windows/Fonts', stderr=f, stdout=subprocess.DEVNULL)
    if proc.returncode or not list(out.glob('q*.jpg')):
        raise RuntimeError(f"{key}: {log.read_text(errors='replace')[:1200]}")
    save(check,dict(sha256=info['sha256'],pages={tag:len(list(out.glob(tag+'*.jpg'))) for tag in ('p','q')},
                    log_bytes=log.stat().st_size))
    print(key, 'scanned', check.read_text(),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=DEFAULT)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--only',nargs='*')
    parser.add_argument('--index-only',action='store_true')
    a = parser.parse_args()
    paths = files(a.root)
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        index = list(pool.map(probe,paths.items()))
        save(BASE/'sources.json',index)
        if not a.index_only:
            list(pool.map(sheets,[(paths[d['id']],d) for d in index if not a.only or d['id'] in a.only]))


if __name__=='__main__':
    main()
