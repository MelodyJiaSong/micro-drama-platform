"""Remote ASR of the finalized mix; no expected text is sent to ASR."""
from pathlib import Path
import difflib
import hashlib
import json
import subprocess
import sys
import unicodedata

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog

P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audio=P/'audio/reference276/preview.m4a'
out=P/'audio/reference276/asr/transcript_final.json'
run=read(P/'audio/reference276/run.json')
assert len(run['jobs'])==len(run['changed_lines'])+len(run['reused_previous_lines']) and not run.get('failures')
assert run['preview_sha256']==sha(audio)
subprocess.run(['ffmpeg','-v','error','-i',str(audio),'-f','null','-'],check=True)
authorization='用户要求三审并改进芯片视频，承接更新预览授权；远程转写仅核对本次实际整集配音，无本地ASR。'
if not out.exists():
    client=MediaClient();log=RequestLog(P)
    result=log.invoke('media_generation_service','creation transcribe',
        {'audio':audio,'out':out,'authorization':authorization,'expected_text_supplied':False},
        lambda:client.provider_cli('creation',['transcribe','--audio',str(audio),'--out',str(out),'--authorization',authorization]))
transcript=read(out)
assert transcript['source_sha256']==sha(audio)
tl=read(P/'production_timeline.review276.json')
norm=lambda text:''.join(c.lower() for c in text if unicodedata.category(c)[0] in {'L','N'})
expected=norm(''.join(row['text'] for row in tl['subtitles']))
actual=norm(transcript['actual_transcription']['text'])
match=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
diffs=[{'operation':tag,'expected':expected[a:b],'actual':actual[c:d]}
       for tag,a,b,c,d in match.get_opcodes() if tag!='equal']
report={'source_audio_sha256':sha(audio),'script_sha256':sha(P/'script.md'),
    'transcript_sha256':sha(out),'similarity':match.ratio(),'expected_characters':len(expected),
    'recognized_characters':len(actual),'differences':diffs,'remote_asr':True,
    'real_listening':'pending_user','scope':'Recognized text comparison only; not voice quality, pronunciation or understanding approval.'}
(P/'_internal/reviews/revision276/audio_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
