"""Detect candidate shot boundaries on the local files, no audio or remote video access.

All decoded presentation timestamps are tested. The visual contact sheets are local-only.
Report candidate segments (not verified cuts). Pin evidence to exact decoded frames separately.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
from statistics import median

import av
import cv2
import numpy as np

from scan import BASE, CACHE, DEFAULT, files, digest

INDEX = BASE/'shot_index'
OUT = CACHE/'shots'
VERSION = 1


def locate(path, result):
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, separators=(',',':'))+'\n', encoding='utf8')
    temp.replace(path)


def frames(path):
    with av.open(str(path), metadata_errors='replace') as v:
        stream = v.streams.video[0]
        stream.thread_count = 1
        for f in v.decode(stream):
            if f.pts is None:
                raise ValueError(f'{path}: presentation timestamp missing')
            yield round(f.time*1000), f


def boundaries(path, cache):
    # Exclude the subtitle strip and outer letterbox, measure both local and global changes.
    # Scale only the luma plane and a sparse sample of chroma to keep the pass inexpensive.
    changes, times = [], []
    prev = None
    for ms, f in frames(path):
        luma = f.planes[0]
        a = np.frombuffer(luma, np.uint8).reshape(luma.height,luma.line_size)
        y = cv2.resize(a[int(f.height*.081):int(f.height*.805),:f.width],(72,36),interpolation=cv2.INTER_AREA)
        chroma = []
        for p in list(f.planes)[1:3]:
            x = np.frombuffer(p,np.uint8).reshape(p.height,p.line_size)
            chroma.append(cv2.resize(x[int(p.height*.08):int(p.height*.80),:p.width],(24,12),interpolation=cv2.INTER_LINEAR))
        c = np.hstack(chroma)
        if prev is not None:
            raw = cv2.absdiff(y,prev[0])
            delta = cv2.mean(raw)[0]
            global_ = cv2.mean(cv2.absdiff(c,prev[1]))[0]
            score = delta+global_*.75
            changes.append(score)
        else:changes.append(0.)
        prev=(y,c)
        times.append(ms)
    if len(times)<1000:
        raise ValueError(f'{path}: truncated')
    with cache.with_suffix('.tmp').open('wb') as w:
        np.savez_compressed(w, t=np.asarray(times,dtype=np.int64), m=np.asarray(changes,dtype=np.float32))
    cache.with_suffix('.tmp').replace(cache)


def split(t, m):
    marks=[0]
    for i in np.flatnonzero(m>5.2):
        if i<2 or i>=len(t)-2 or m[i]<m[i-1] or m[i]<m[i+1]:
            continue
        ref=median([float(v) for v in m[max(0,i-5):i]]+[float(v) for v in m[i+1:i+6]])
        if (m[i]<ref*2.33+4.8 and (m[i]<27 or m[i]<ref*1.49+4)) or m[i]<5.5:
            continue
        if t[i]-t[marks[-1]] < 241:
            if len(marks)>1 and m[i]>m[marks[-1]]:marks[-1]=int(i)
        else:
            marks.append(int(i))
    lengths=np.diff(t)
    tick=int(np.median(lengths))
    gaps=int((lengths>3*tick).sum())
    backwards=int((lengths<0).sum())
    rows=[]
    # Long moves and dissolves can contain more than one architectural composition.
    for a,b in zip(marks,marks[1:]+[len(t)]):
        n=1+int(max(0,t[b-1]-t[a])//7400)
        for j in range(n):
            start=a+(b-a)*j//n
            end=a+(b-a)*(j+1)//n
            k=(start+end-1)//2
            rows.append([int(t[start]),int(t[k]),int(t[end-1]),k,round(float(m[a]),2) if j==0 else 0])
    return dict(frames=len(t),first_ms=int(t[0]),last_ms=int(t[-1]),median_tick_ms=tick,
                gaps_over_three_ticks=gaps,pts_regressions=backwards,candidate_segments=len(marks),
                fields=['first_ms','sample_ms','last_ms','sample_frame_zero_based','boundary_strength_or_zero_for_long_take'],
                samples=rows)


def visual(path, key, data):
    dest=OUT/key
    dest.mkdir(parents=True,exist_ok=True)
    rows=data['samples']
    pointer=0
    cols,count,width,height,strip=10,80,156,82,14
    for k,(ms,f) in enumerate(frames(path)):
        if pointer>=len(rows):break
        if k!=rows[pointer][3]:continue
        if ms!=rows[pointer][1]:
            raise ValueError('Decode differs at '+key+' '+str(k))
        slot=pointer%count
        if slot==0:
            sheet=np.zeros((count//cols*(height+strip),cols*width,3),np.uint8)
        x,y=slot%cols*width,slot//cols*(height+strip)
        frame=f.reformat(width=width,height=height,format='bgr24').to_ndarray()
        sheet[y:y+height,x:x+width]=frame
        cv2.putText(sheet,f'{key}  {pointer:04d}  {ms//1000:04d}',(x+3,y+height+11),
                    cv2.FONT_HERSHEY_SIMPLEX,.336,(213,230,240),1,cv2.LINE_AA)
        if slot==count-1 or pointer==len(rows)-1:
            file=dest/f'{pointer//count:03d}.jpg'
            if not cv2.imwrite(str(file),sheet,[cv2.IMWRITE_JPEG_QUALITY,91]):
                raise OSError(str(file))
        pointer+=1
    if pointer!=len(rows):raise ValueError('Incomplete sheet: '+key)


def one(job):
    cv2.setNumThreads(1)
    key,path,src=job
    out=INDEX/(key+'.json')
    if out.exists():
        done=json.loads(out.read_text(encoding='utf-8'))
        if (done.get('version')==VERSION and done.get('source')==src['sha256'] and
            all((OUT/key/f'{j:03d}.jpg').is_file() for j in range((len(done['samples'])+79)//80))):
            print(key,'reused',flush=True)
            return
    if digest(path)!=src['sha256']:raise ValueError('Source changed: '+key)
    cache=OUT/f"{key}-{src['sha256'][:12]}-v{VERSION}.npz"
    if not cache.exists():boundaries(path,cache)
    with np.load(cache) as a:
        data=dict(disc=key,version=VERSION,source=src['sha256'],**split(a['t'],a['m']))
    if abs(data['last_ms']-src['duration_ms'])>3000:
        print(key,'check last timestamp against duration',data['last_ms'],src['duration_ms'],flush=True)
    print(key,data['frames'],'decoded',data['candidate_segments'],'segments',len(data['samples']),'samples',flush=True)
    visual(path,key,data)
    locate(out,data)
    print(key,'sheets ready',flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('keys',nargs='*')
    cli.add_argument('--workers',type=int,default=2)
    opts=cli.parse_args()
    sources={v['id']:v for v in json.loads((BASE/'sources.json').read_text(encoding='utf8'))}
    paths=files(DEFAULT)
    INDEX.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    order=opts.keys or 'F1D2 F1D3 F2D2 F2D3 F3D1 F3D2 F1D4 F3D3 F2D4 F3D4 F3D5 F3D6 F2D1 F1D1'.split()
    with ProcessPoolExecutor(max_workers=opts.workers) as pool:
        list(pool.map(one, [(k,paths[k],sources[k]) for k in order]))
