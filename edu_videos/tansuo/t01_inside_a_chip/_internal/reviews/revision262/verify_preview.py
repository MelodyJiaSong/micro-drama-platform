from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import difflib
import hashlib
import json
import re
import subprocess
import unicodedata
import numpy as np
from PIL import Image, ImageDraw

P=Path(__file__).resolve().parents[3]
ROOT=P.parents[2]
R=P/'_internal/reviews/revision262'
W=P/'renders/review262/storyboard_cut'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def norm(t):return ''.join(c.lower() for c in t if unicodedata.category(c)[0] in {'L','N'})

preview=read(P/'previews/review262_zh/preview.json')
video=ROOT/preview['video'];audio=ROOT/preview['source_audio']
assert sha(video)==preview['video_sha256'] and sha(audio)==preview['source_audio_sha256']
timeline=read(P/'production_timeline.review262.json')
shots=timeline['shots'];frames=W/'frame_checks_3points';frames.mkdir(exist_ok=True)
def extract(task):
    shot,point,t=task
    output=frames/f"{shot['id']}_{point}.jpg"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.6f}','-i',str(video),'-frames:v','1','-threads','1',str(output)],check=True)
    expected=W/'endcard.png' if shot['id']=='endcard' else P/'storyboard'/shot['image']
    a=np.asarray(Image.open(output).convert('RGB').resize((320,180)),dtype=np.float32)
    b=np.asarray(Image.open(expected).convert('RGB').resize((320,180)),dtype=np.float32)
    mae=float(np.abs(a-b).mean())
    return {'shot':shot['id'],'scene':shot['scene'],'point':point,'time':round(t,6),'frame':output.relative_to(ROOT).as_posix(),'mae':mae,'match':mae<8}
tasks=[]
for s in shots:
    for point,t in [('start',s['offset']+.15),('mid',s['offset']+s['duration']/2),('end',s['offset']+s['duration']-.15)]:tasks.append((s,point,t))
with ThreadPoolExecutor(max_workers=4) as pool:checks=list(pool.map(extract,tasks))
write(W/'frame_verification_3points.json',{'video':preview['video'],'video_sha256':sha(video),'checks':checks,'all_match':all(x['match'] for x in checks)})
sheets=R/'contact_sheets';sheets.mkdir(exist_ok=True)
for scene in dict.fromkeys(s['scene'] for s in shots):
    subset=[x for x in checks if x['scene']==scene];canvas=Image.new('RGB',(1440,300*(len(subset)//3)),(14,20,27));draw=ImageDraw.Draw(canvas)
    for i,x in enumerate(subset):
        x0=(i%3)*480;y0=(i//3)*300
        canvas.paste(Image.open(ROOT/x['frame']).convert('RGB').resize((480,270)),(x0,y0))
        draw.text((x0+6,y0+276),f"{x['shot']} {x['point']} {x['time']:.2f}s",fill='white')
    canvas.save(sheets/f'{scene}.jpg',quality=88)
transcript=read(P/'audio/reference262/asr/transcript_final.json')
assert transcript['source_sha256']==sha(audio)
actual=transcript['actual_transcription']['text']
expected=''.join(x['text'] for x in timeline['subtitles'])
matcher=difflib.SequenceMatcher(None,norm(expected),norm(actual),autojunk=False)
diffs=[{'operation':tag,'expected':norm(expected)[a:b],'actual':norm(actual)[c:d]} for tag,a,b,c,d in matcher.get_opcodes() if tag!='equal']
def pcm(path):return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar','48000','-ac','1','-f','s16le','-'])
video_pcm=pcm(video);audio_pcm=pcm(audio)
stream_match=video_pcm==audio_pcm[:len(video_pcm)]
audio_report={'audio':preview['source_audio'],'source_sha256':sha(audio),'video':preview['video'],'video_sha256':sha(video),'asr_text_similarity':matcher.ratio(),'asr_differences':diffs,'expected_chars':len(norm(expected)),'recognized_chars':len(norm(actual)),'mp4_audio_equals_reference_pcm_prefix':stream_match,'mp4_pcm_sha256':hashlib.sha256(video_pcm).hexdigest(),'actual_listening':'pending_user','scope':'remote ASR words and source/stream consistency; no tonal, voice naturalness or lip-sync claim'}
write(R/'audio_verification.json',audio_report)
print(json.dumps({'frames':len(checks),'all_frames_match':all(x['match'] for x in checks),'failed_frames':[x for x in checks if not x['match']],'asr_text_similarity':matcher.ratio(),'asr_differences':diffs,'stream_pcm_match':stream_match},ensure_ascii=False,indent=2))
assert all(x['match'] for x in checks)
assert stream_match
