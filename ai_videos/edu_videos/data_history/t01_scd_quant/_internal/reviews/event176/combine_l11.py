"""Join two remote speech outputs at an unchanged sentence boundary."""
from pathlib import Path
import hashlib
import json
import subprocess
import wave

ROOT = Path(__file__).resolve().parents[5]
P = ROOT / 'edu_videos/data_history/t01_scd_quant'
OUT = P / 'audio/preview/event176/en'
PARTS = OUT / 'l11_segments'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: p.relative_to(ROOT).as_posix()
spec = json.loads((PARTS / 'gen.json').read_text(encoding='utf-8'))
source = []
pcm = []
for item in spec['items']:
    audio = PARTS / f"{item['id']}_s1.wav"
    record = json.loads(audio.with_suffix('.json').read_text(encoding='utf-8'))
    assert record['text'] == item['text'] and record['sha256'] == sha(audio)
    assert record['model'] == 'seed_audio' and record['voice_id'] == '7200262470802346557'
    pcm.append(subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),
               '-ar','48000','-ac','1','-f','s24le','pipe:1']))
    source.append({'wav':rel(audio),'sha256':sha(audio),'text':record['text'],
                   'job_id':record['job_id'],'model':record['model'],'voice_id':record['voice_id']})
full = ' '.join(s['text'] for s in source)
gen = json.loads((OUT / 'lines/v_7de19cb6/gen.json').read_text(encoding='utf-8'))
item = next(i for i in gen['items'] if i['text'] == full)
audio = OUT / 'lines/v_7de19cb6' / f"{item['id']}_s1.wav"
gap = .15
with wave.open(str(audio),'wb') as stream:
    stream.setnchannels(1)
    stream.setsampwidth(3)
    stream.setframerate(48000)
    stream.writeframes(pcm[0] + b'\0' * int(48000*gap)*3 + pcm[1])
record = {'kind':'concatenated_remote_tts_segments','request_id':None,'job_id':None,
          'model':'seed_audio','voice_id':'7200262470802346557',
          'options':{'voice_id':'7200262470802346557'},'text':full,'attempt':1,
          'audio':audio.name,'sha256':sha(audio),'source_jobs':[s['job_id'] for s in source],
          'segments':source,'assembly':{'operation':'PCM concatenation','gap_seconds':gap,
          'text_changed':False,'listening_status':'pending'},
          'failed_whole_line_jobs':['89a7020f-ecf7-5b89-8256-d18840d53fa0','8b04b9aa-2811-5cc6-9be2-da85eea94fd2']}
audio.with_suffix('.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
(P/'reviews/event176/l11_assembly.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print('Assembled exact reviewed l11 from two remote outputs; no full-line job is claimed.')
