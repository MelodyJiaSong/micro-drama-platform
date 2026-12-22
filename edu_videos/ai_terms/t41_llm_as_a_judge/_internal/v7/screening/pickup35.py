from speak import here,lines,Topic,voice_config,episode,media_audio,CharacterDialogueReview,HotspotReviewGate
from concurrent.futures import ThreadPoolExecutor
from tools.media_audio import LineRecords
import numpy as np,soundfile as sf,json,hashlib
from audio_stage import trimmed, SR
text=list(lines())[34][3]
home=here/'audio'/'l35b'
HotspotReviewGate().check(here,'pre_audio')
CharacterDialogueReview(here).require_pass()
cfg=voice_config(Topic(episode))
stable=media_audio.audio_request_id
def request(model,text,attempt,options,retry_of=None):
    if retry_of:raise RuntimeError(retry_of)
    return stable(model,text,attempt,options)
media_audio.audio_request_id=request
def take(job):
    i,phrase=job
    lid=f'part{i}'
    base=home/lid
    base.mkdir(exist_ok=True,parents=True)
    spec=dict(voice=dict(voice_id=cfg['voice_id']),items=[dict(id=lid,text=phrase,seeds=[1])])
    p=base/'gen.json'
    p.write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')
    media_audio.run_manifest(p,[])
    wav=base/f'{lid}_s1.wav'
    rec=LineRecords(base).get(wav.with_suffix('.json').name)
    assert rec['sha256']==hashlib.sha256(wav.read_bytes()).hexdigest()
    return trimmed(wav),rec
parts=text.split('。')
assert len(parts)==6
phrases=['。'.join(parts[:2])+'。','。'.join(parts[2:])]
assert ''.join(phrases)==text
with ThreadPoolExecutor(2) as pool:
    a,b=pool.map(take,enumerate(phrases,1))
wav=home/'l35_s1.wav'
sf.write(str(wav),np.concatenate([a[0],np.zeros(int(SR*.31)),b[0]]),SR,subtype='PCM_24')
LineRecords(home).put('l35_s1.json',dict(text=text,sha256=hashlib.sha256(wav.read_bytes()).hexdigest(),parts=[a[1],b[1]],audio=wav.name))
print(sf.info(str(wav)).duration)
