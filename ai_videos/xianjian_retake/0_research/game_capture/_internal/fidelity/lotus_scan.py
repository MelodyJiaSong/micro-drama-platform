from pathlib import Path
import json
import sys

from scan import detect, sha

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
DRAMA=HERE.parents[3]
EP=DRAMA/'episodes/ep01'
GAME=EP/'previews/ep03_lotus_game110'
RECORD=EP/'_internal/island_v4/lotus110'
WORK=HERE/'lotus'
def read(path):
    return json.loads(path.read_bytes())

def collect():
    sys.path.insert(0,str(ROOT/'Pal98/_capture'))
    from frames import Frames
    evidence=read(GAME/'_internal/evidence.json')
    video=read(GAME/'preview.json')
    assert evidence['video']==video['sha256']==sha(ROOT/video['video'])
    WORK.mkdir(exist_ok=True)
    records={}
    results=[]
    try:
        for idx,(step,timing) in enumerate(zip(evidence['parts'],video['items'],strict=True),1):
            name=step['run']
            if name not in records:
                assert sha(RECORD/name/'events.tsv')==evidence['runs'][name]['events']
                records[name]=Frames(RECORD/name)
            v=records[name]
            a,b=step['start'],step['stop']
            first=v.at(a)
            while first and v.ts[first-1]==a:
                first-=1
            stop=v.at(b-1)+1
            report=detect((int(v.ts[j]),v.frame(j)[:,:,:3]) for j in range(first,stop))
            report.update(part=idx,from_ms=a,clip=timing['t'],run=name,events=step['events'])
            results.append(report)
            print(idx,report['frames'],len(report['wide']),len(report['changes']),len(report['pulses']),[(q['box'],q['repeat'])for q in report['pulses'][:5]])
        (WORK/'raw.json').write_text(json.dumps(results,separators=(',',':')),'utf8')
    finally:
        for v in records.values():
            v.close()
if __name__=='__main__':
    collect()
