"""从本剧实际导出版本取切点和快变前后帧。只筛查，不给动作打通过。"""
import argparse
import bisect
import hashlib
import json
from collections import deque
from pathlib import Path

import cv2
import numpy as np


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def collect(folder):
    root=Path(__file__).resolve().parents[3]
    path=folder.resolve()/'preview.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    video=root/data['video']
    sig=digest(video)
    if sig != data['sha256']:
        raise ValueError('影片与清单版本不一致，先重建时间轴')
    out=path.parent/'_internal'/'cuts'/sig[:12]
    out.mkdir(parents=True,exist_ok=True)
    cap=cv2.VideoCapture(str(video))
    fps=cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or fps<=0:
        raise ValueError('视频无法解码')
    shots=data['items']
    starts=[round(i['t']*fps) for i in shots]
    if not starts or starts[0]!=0 or starts!=sorted(set(starts)):
        raise ValueError('无法按场镜定位，请检查时间轴')
    window=max(2,round(.21*fps))
    frames=deque(maxlen=2*window+1)
    queue=set(starts[1:])
    gaps={}
    prev=None
    rows=[]
    strips=[]

    def emit(t,last):
        if not 0<t<=last:
            return
        idx=bisect.bisect_right(starts,t)-1
        shot=shots[idx]
        indices=[max(0,t-window),t-1,t,min(last,t+window)]
        thumbs=[]
        for n in indices:
            thumb=frames[n-last-1].copy()
            for width,color in [(3,(0,0,0)),(1,(255,255,255))]:
                cv2.putText(thumb,f"{shot['chapter']}/{shot['shot']}  {n}",(3,15),
                            cv2.FONT_HERSHEY_SIMPLEX,.43,color,width)
            thumbs.append(thumb)
        page=f'cuts-{len(rows)//7+1:03d}.jpg'
        rows.append(dict(frame=t,seconds=round(t/fps,4),chapter=shot['chapter'],
                         shot=shot['shot'],boundary=t in starts,delta=gaps[t],sample=indices,page=page))
        strips.append(np.hstack(thumbs))
        if len(strips)==7:
            write_page(page)

    def write_page(name):
        cv2.imencode('.jpg',np.vstack(strips),[cv2.IMWRITE_JPEG_QUALITY,94])[1].tofile(str(out/name))
        strips.clear()

    count=0
    while True:
        ok,a=cap.read()
        if not ok:
            break
        thumb=cv2.resize(a,(288,round(288*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
        frames.append(thumb)
        small=cv2.resize(thumb,(64,36),interpolation=cv2.INTER_AREA)
        if prev is not None:
            delta=float(np.mean(cv2.absdiff(small,prev)))
            # Extra candidates help catch short inserts inside generated clips.
            if delta>=16:
                queue.add(count)
            if count in queue:
                gaps[count]=round(delta,3)
        prev=small
        if count-window in queue:
            emit(count-window,count)
        count+=1
    cap.release()
    if abs(count-fps*data['duration'])>1.5 or starts[-1]>=count:
        raise ValueError('实际解码长度不符。变帧率片需按原始时间戳另查')
    for t in sorted(queue):
        if t>=count-window:
            emit(t,count-1)
    if strips:
        write_page(rows[-1]['page'])
    if len(rows)!=len(queue):
        raise ValueError('未覆盖全部切点')
    doc=dict(sha256=sig,timeline=digest(path),fps=fps,frames=count,
             status='待人工连看，画面差异不代表穿帮',cuts=rows)
    (out/'index.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'{count} 帧，{len(starts)-1} 处镜间交接，{len(rows)-len(starts)+1} 处额外候选。{out}')
    return doc


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('preview',type=Path,help='本剧预览目录')
    collect(parser.parse_args().preview)

