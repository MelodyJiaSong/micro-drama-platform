"""Strict full-cut verification and remote ASR of the actual native mix."""
import difflib,hashlib,json,subprocess,sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';read=lambda p:json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pcm(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-f','md5','-']).decode().strip()
edit=read(R/'edit_decisions.json');video=ROOT/edit['video'];assert sha(video)==edit['video_sha256'];events=edit['events'];assert len(events)==27
subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]));vs=next(s for s in probe['streams']if s['codec_type']=='video');expected_frames=sum(round(e['duration']*24)for e in events);assert int(vs['nb_frames'])==expected_frames
assert(vs['width'],vs['height'])==(1280,720);assert len([l for e in events for l in e['lines']])==49
origins=[]
for e in events:
    if e['id']=='endcard':continue
    source=ROOT/e['source'];assert sha(source)==e['source_sha256'];assert source.is_relative_to(P/'renders/production278/native')
    original=source
    if source.parent.name in {'surface_repair','structure_repair','face_projection_repair_v3'}:original=source.parent.parent/'video.mp4';assert pcm(source)==pcm(original)
    generation=read(original.parent/'generation.json');state=read(original.parent/'state.json');assert state['status']=='downloaded_candidate'
    origins.append({'shot':e['id'],'source':e['source'],'source_sha256':e['source_sha256'],'original_native':original.relative_to(ROOT).as_posix(),'original_native_sha256':sha(original),'submit_id':state['receipt']['submit_id'],'credit_count':generation.get('credit_count'),'derived_audio_pcm_identical':source==original or pcm(source)==pcm(original)})
audio=R/'final_asr/native_mix.m4a';audio.parent.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-vn','-c:a','copy',str(audio)],check=True);transcript=audio.parent/('transcript_'+sha(audio)[:12]+'.json')
if not transcript.exists():
    auth='用户授权Seedance正片与剪辑交付；远程ASR核对实际整集原生音轨，无预期文本，无本地模型。'
    RequestLog(P).invoke('media_generation_service','creation transcribe final native episode',{'source_video':RequestLog.file(video),'audio':RequestLog.file(audio),'out':transcript,'authorization':auth,'expected_text_supplied':False},lambda:MediaClient().provider_cli('creation',['transcribe','--audio',str(audio),'--out',str(transcript),'--authorization',auth]))
tr=read(transcript);assert tr['source_sha256']==sha(audio)
normalize=lambda s:''.join(c.lower()for c in s if unicodedata.category(c)[0]in{'L','N'})
expected=''.join(l['text']for e in events for l in e['lines']);actual=tr['actual_transcription']['text'];a=normalize(expected);b=normalize(actual);match=difflib.SequenceMatcher(None,a,b,autojunk=False)
diff=[{'operation':tag,'expected':a[x:y],'actual':b[u:v]}for tag,x,y,u,v in match.get_opcodes()if tag!='equal']
receipts=[]
for path in(P/'renders/production278/native').glob('*/generation.json'):
    g=read(path);receipt=g.get('receipt',{});credit=receipt.get('credit_count')
    if credit is not None:receipts.append({'submit_id':receipt.get('submit_id'),'credits':credit,'shot':path.parent.name})
unique={r['submit_id']:r for r in receipts};known=sum(r['credits']for r in unique.values())
report={'video':edit['video'],'video_sha256':sha(video),'duration':float(probe['format']['duration']),'strict_full_decode':'pass','expected_frames':expected_frames,'actual_frames':int(vs['nb_frames']),'scenes':8,'shots':26,'dialogue_lines':49,'native_audio_origins':origins,'preview_TTS_seconds':0,'background_music_added':False,'source_audio_sha256':sha(audio),'remote_asr_transcript':transcript.relative_to(ROOT).as_posix(),'remote_asr_sha256':sha(transcript),'expected_characters':len(a),'recognized_characters':len(b),'asr_similarity':match.ratio(),'differences':diff,'actual_text':actual,'known_credits_from_unique_generation_receipts':known,'receipt_count':len(unique),'billing_scope':'known returned credits only; failed uploads with no credit field remain unknown, not invented as 0','boundaries':['Remote recognized text and decode/frame/source proofs only.','No auditory review: runtime audio input unsupported, see audio_capability_probe.json.','No continuous browser playback or precise lip-sync claim; independent sampled final-cut checks are separate.'],'probe':probe}
write(R/'episode_machine_checks.json',report)
print(json.dumps({k:report[k]for k in ['duration','actual_frames','asr_similarity','differences','known_credits_from_unique_generation_receipts']},ensure_ascii=False))
