"""Re-use verified remote timestamps for unchanged speech; splice the new l08 transcript."""
from pathlib import Path
import hashlib
import json
import sys
import soundfile as sf
import numpy as np

topic=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(topic.parents[2]))
from tools.edu_video import trimmed,SR
from tools.media_audio import LineRecords

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def get(path):
    return json.loads(path.read_text('utf8'))

def align():
    d=topic/'audio/preview'
    src=topic/'audio/lines'
    mix=d/'preview.m4a'
    old=d/'transcript_adb45b1c4baf.json'
    line=src/'l08_s2.wav'
    clip=d/f'clip_l08_{sha(line)[:12]}.json'
    first,patch=get(old),get(clip)
    assert first['source_sha256'].startswith('adb45b1c4baf') and patch['source_sha256']==sha(line)
    assert patch['http_status']==first['http_status']==200
    assert get(src/'takes.json')=={'l08':2}
    assert sha(mix).startswith('c1badb7bc11d')
    timeline=get(d/'timeline.json')
    shots=timeline['shots']
    before=shots[7]['start']
    delta=(len(trimmed(line))-len(trimmed(src/'l08_s1.wav')))/SR
    segment_delta=timeline['total']-229.433
    words=[]
    records=LineRecords(src)
    compare=get(d/'compare.json')
    for shot in shots:
        lid=shot['id']
        path=Path(shot['lines'][0]['wav'])
        rec=records.get(path.with_suffix('.json').name)
        assert sha(path)==rec['sha256'] and rec['text']==compare[lid]['expected']
        if lid=='l08':
            # Place remote word offsets relative to the same trimmed take as the mix.
            signal,sr=sf.read(line,dtype='float32')
            y=trimmed(line)
            offset=signal.tobytes().find(y.tobytes())
            assert offset>=0 and sr==SR
            shift=before-offset/4/SR
            selected=patch['actual_transcription']['words']
            compare[lid]['heard']=''.join(w['text'] for w in selected)
        else:
            shift=0 if lid<'l08' else delta if lid<='l10' else segment_delta
            start=shot['start']-shift
            selected=[w for w in first['actual_transcription']['words'] if start-.15<=(w['start']+w['end'])/2<=start+shot['duration']+.15]
        words.extend(dict(w,start=w['start']+shift,end=w['end']+shift) for w in selected)
    merged=dict(scope='alignment from previous full mix and replacement l08 only. No new full-mix ASR.',mix_sha256=sha(mix),sources={x.name:sha(x) for x in (old,clip)},words=words)
    (d/'alignment.json').write_text(json.dumps(merged,ensure_ascii=False,indent=1),encoding='utf8')
    (d/'compare.json').write_text(json.dumps(compare,ensure_ascii=False,indent=2),encoding='utf8')
    print(merged['scope'],len(words))
if __name__=='__main__':align()
