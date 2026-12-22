from speak import here,episode,lines
import sys,json,hashlib,subprocess
sys.path.insert(0,str(episode.parents[2]/'tools'))
from audio_preview import mix,rel
from edu_video import trimmed,SR
from tools.service_request import RequestLog
from tools.media_client import MediaClient

def chapter(i):
    target=here/'mix'/('5b' if i==5 else str(i))
    target.mkdir(parents=True,exist_ok=True)
    shots=[]
    t=1.5
    for c,j,title,body in lines():
        if str((c-1)*8+j) not in json.loads((here/"newtext.json").read_text("utf8")):continue
        k=(c-1)*8+j
        lid=f'l{k:02}'
        path=here/'audio'/('l35b' if lid=='l35' else lid)/f'{lid}_s1.wav'
        record=json.loads((path.parent/'_internal/records.json').read_text('utf8'))['records'][f'{lid}_s1.json']
        assert record['text']==body and record['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        duration=len(trimmed(path))/SR
        shots.append(dict(start=t,duration=duration,id=lid,scene=f's{c}',lines=[dict(start=0,end=duration,wav=rel(path),text=body)]))
        t+=duration+(1.65 if j==8 else .72)
        print(lid,round(duration,2),round(len(body)/duration,2),flush=True)
    assert len(shots)==9
    meta=target/'timeline.json'
    if not meta.exists():
        mix(shots,t,target)
        meta.write_text(json.dumps(shots,ensure_ascii=False,indent=1),encoding='utf8')
    else:assert json.loads(meta.read_text('utf8'))==shots
    return target

def asr(target):
    src=target/'preview.m4a'
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    out=target/'transcript.json'
    if not out.exists():
        client=MediaClient()
        argv=['transcribe','--audio',str(src),'--out',str(out),'--authorization','教学片 谁来给人工智能打分 中文整章试听经媒体生成服务远程转写以检查发音与同步字幕']
        RequestLog(here).invoke('media_generation_service','creation transcribe',dict(argv=argv,source_sha256=sha),lambda:client.provider_cli('creation',argv))
    doc=json.loads(out.read_text('utf8'))
    assert doc['source_sha256']==sha and doc['http_status']==200
    words=doc['actual_transcription']['words']
    for s in json.loads((target/'timeline.json').read_text('utf8')):
        heard=''.join(w['text'] for w in words if s['start']-.2<=(float(w['start'])+float(w['end']))/2<s['start']+s['duration']+.2)
        print(s['id'],heard)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        dest=chapter(int(arg))
        asr(dest)
