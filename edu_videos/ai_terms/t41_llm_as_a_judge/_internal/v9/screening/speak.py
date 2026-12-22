import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
episode=here.parents[2]
sys.path.insert(0,str(episode.parents[2]))
from tools import media_audio
from tools.edu_video import Topic,voice_config
from tools.character_dialogue import CharacterDialogueReview
from tools.hotspot_review_gate import HotspotReviewGate

def lines():
    for i in range(1,6):
        p=here/f'c{i}.txt'
        if not p.exists():break
        src=p.read_text('utf-8-sig').strip().splitlines()
        assert len(src)==(2 if i==1 else 8),(i,len(src))
        for j,line in enumerate(src,1):
            title,body=line.strip().split('|')
            yield i,(8 if i==1 and j==2 else j),title,body

def prepare():
    script=[]
    for i,j,title,body in lines():
        if j==1:script.append(f"## s{i} {title}")
        script.append(f"- l{(i-1)*8+j:02}: {body}")
    (here/'script.md').write_text('\n'.join(script)+'\n',encoding='utf8')

def voice(ids):
    HotspotReviewGate().check(here,'pre_audio')
    CharacterDialogueReview(here).require_pass()
    config=voice_config(Topic(episode,'zh'))
    original=media_audio.audio_request_id
    def stable(model,text,attempt,options,retry_of=None):
        if retry_of:raise RuntimeError(f"任务结果未明确，先核对 {retry_of}")
        return original(model,text,attempt,options)
    media_audio.audio_request_id=stable
    for i,j,title,body in lines():
        lid=f'l{(i-1)*8+j:02}'
        if lid not in ids:continue
        spec={'voice':{'voice_id':config['voice_id']},'items':[{'id':lid,'text':body,'seeds':[1]}]}
        manifest=here/'audio'/lid/'gen.json'
        manifest.parent.mkdir(parents=True,exist_ok=True)
        if manifest.exists():
            assert json.loads(manifest.read_text('utf8'))==spec
        else:
            manifest.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf8')
        media_audio.run_manifest(manifest,[])
if __name__=='__main__':
    if sys.argv[1:]:voice(sys.argv[1:])
    else:prepare()
