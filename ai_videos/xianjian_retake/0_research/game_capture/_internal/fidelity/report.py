"""Build the first event ledger for the frozen pair. No automatic acceptance."""
from __future__ import annotations
import cv2
import numpy as np
import json
from pathlib import Path
from lotus_scan import EP, WORK, RECORD, GAME, ROOT, DRAMA, read
from check import check_rows, require
from scan import sha

PREVIEW=EP/'previews/ep03_lotus_glow122'
ARCHIVE=ROOT/'.audit/adhoc_agents/2026-12-25/lotus123'
LAYOUT=EP/'_internal/island_v4/lotus_glow122'
NAV=DRAMA/'2_世界观人设/_internal/review_navigation.json'
rel=lambda p:p.relative_to(ROOT).as_posix()


def lit_count(image: np.ndarray) -> int:
    mask=cv2.inRange(image,(218,225,80),(226,236,90))
    boxes=cv2.connectedComponentsWithStats(mask)[2][1:]
    areas=[r for r in boxes if r[-1]>100]
    if not areas or any(x<2 or y<2 or x+w>=image.shape[1]-1 or y+h>=image.shape[0]-1
                        for x,y,w,h,_ in areas):
        raise ValueError('裁切或颜色不明，不能计数')
    return len(areas)


def build() -> dict:
    data={}
    def bind(p:Path,expected:str|None=None):
        digest=sha(p)
        if expected:
            require(digest==expected,'材料已变化 '+str(p))
        data[rel(p)]=digest
        return digest
    frozen=WORK/'review-lock.json'
    bind(frozen)
    for name,expected in read(frozen).items():
        bind(ROOT/name,expected)
    docs=[]
    for folder in (GAME,PREVIEW):
        bind(folder/'preview.json')
        d=read(folder/'preview.json')
        bind(ROOT/d['video'],d['sha256'])
        docs.append(d)
    game,prev=docs
    track=read(LAYOUT/'track.json')
    bind(PREVIEW/'full.blend',track['layout'])
    for f in ['track.json','fracture.json','reopen.json']:
        bind(LAYOUT/f)
    bind(GAME/'_internal/evidence.json')
    bind(ROOT/prev['pairedPreview']['path'],prev['pairedPreview']['sha256'])
    bind(WORK/'raw.json')
    bind(WORK/'notes.json')
    reviews=[]
    for kind,name in [('source','first'),('compare','second')]:
        source=ARCHIVE/(name+'.txt')
        logs=[json.loads(l) for l in (ARCHIVE/(name+'.jsonl')).read_text('utf8').splitlines()]
        require(logs[-1]['type']=='turn.completed' and logs[-2]['item']['text'].strip()==source.read_text('utf8').strip(),'审查未完成')
        require(not reviews or thread==logs[0]['thread_id'],'审稿人发生变化')
        thread=logs[0]['thread_id']
        bind(source)
        reviews.append(dict(stage=kind,text=source.read_text('utf8').strip(),path=rel(source)))
    require((ARCHIVE/'first.txt').stat().st_mtime<(ARCHIVE/'prev0.jpg').stat().st_mtime,'未先冻结原作观察')
    raw=read(WORK/'raw.json')
    notes=read(WORK/'notes.json')
    parts=[]
    for item,r in zip(game['items'],raw,strict=True):
        parts.append(dict(chapter=item['chapter'],shot=item['shot'],t=item['t'],end=item['end'],title=item['title'],frames=r['frames'],run=r['run'],
                          wide=len(r['wide']),local=len(r['changes']),scatter=len(r['scattered']),
                          events=[dict(t=round(item['t']+(a-r['from_ms'])/1000,3),type=b,code=c) for a,b,c in r['events']]))
    pulses=[(r,p) for r in raw for p in r['pulses']]
    require(len(pulses)==1,'重复变化候选数有变化，先复看')
    chunk,signal=pulses[0]
    require(chunk['part']==15 and signal['pixels']==256 and signal['box']==[64,128,32,15],'原作亮砖区域变了')
    import sys
    sys.path.insert(0,str(ROOT/'Pal98/_capture'))
    from frames import Frames
    capture=Frames(RECORD/chunk['run'])
    try:
        values=[]
        for t in sorted({t for t,_ in signal['values']}):
            img=capture.frame(capture.at(t))
            values.append(dict(t=round(chunk['clip']+(t-chunk['from_ms'])/1000,3),levels=[int(img[y,x,1])for x,y in [(80,135),(64,143),(96,143),(80,151)]]))
        levels=np.array([v['levels']for v in values])
        source_count=int((np.ptp(levels,axis=0)>10).sum())
        require(source_count==1 and np.ptp(levels[:,0])>10,'亮砖定位变化')
    finally:
        capture.close()
    shots={}
    for item,group,cam in zip(prev['items'],prev['seedance']['groups'],track['shots'],strict=True):
        key=item['key']
        subject=group['shots'][0]
        require(key==cam['key']==subject['staging']['key'],'机位关联错误')
        image=group['inputs'][0]
        bind(ROOT/image['path'],image['sha256'])
        bind(ROOT/item['image'])
        shots[key]=dict(t=item['t'],end=item['end'],title=item['title'],group=group['id'],
                        ref=image['path'],picture=item['image'],camera=subject['staging']['camera'],
                        prompt='\n'.join([group['prefix'],subject['text'],group['suffix']]))
    check_rows(notes,parts,set(shots))
    measured={k:lit_count(cv2.imread(str(ROOT/shots[k]['ref']))) for k in ['s37_st21','s37_st25']}
    contradictions=[k for k,s in shots.items() if '四块石砖带淡青白内光' in s['prompt'] and source_count!=4]
    alerts=['signal'] if contradictions or any(n!=source_count for n in measured.values()) else []
    signal_data=dict(period=signal['repeat'],box=signal['box'],pixels=signal['pixels'],levels=values,
                     measured=measured,contradictions=contradictions,sourceCount=source_count)
    return dict(game=rel(GAME),preview=rel(PREVIEW),original=game['video'],cut=prev['video'],revision=prev['editVersion'],
                frames=sum(t['frames']for t in parts),parts=parts,shots=shots,rows=notes,reviews=reviews,evidence=data,
                alerts=alerts,signal=signal_data)


if __name__=='__main__':
    data=build()
    target=WORK/'report.json'
    target.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n','utf8')
    print(data['signal'])
    print(len(data['evidence']),'files',rel(target))
    if '--register' in __import__('sys').argv:
        nav=read(NAV)
        audit=dict(id='lotus',title='荷叶水阵 · 原作与预演',path=rel(target),digest=sha(target))
        nav['fidelity']=[audit]+[a for a in nav.get('fidelity',[]) if a['id']!=audit['id']]
        NAV.write_bytes((json.dumps(nav,ensure_ascii=False,indent=2)+'\n').encode())
