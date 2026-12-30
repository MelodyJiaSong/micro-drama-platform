import hashlib
import json
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
WORK=TOPIC/'_internal/english_delivery270'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
c=read(WORK/'candidate.json');assert c['attempt']=='v3'
t=read(TOPIC/c['timeline']);machine=read(WORK/'verification_v3/summary.json');publish=read(WORK/'publish_verification.json')
review=WORK/'final_visual_v3_review.md'
assert hashlib.sha256(review.read_bytes()).hexdigest()=='f3b41cb3b5d280e1813b0e7d545f50f62938bfa73214f68bed664bd37c01d1eb'
assert machine['video_sha256']==c['sha256'] and publish['downloads'][0]['sha256']==c['sha256']
delivery={'followup':270,'version':'english270_v3','language':'en','platform':'youtube',
    'files':{'en':{'file':c['video'],'timeline':c['timeline'],'sha256':c['sha256'],'duration_seconds':t['final_duration'],'bytes':(TOPIC/c['video']).stat().st_size,
    'preview_url':'http://127.0.0.1:5174/episode-preview?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori%2Fpreviews%2Fenglish270_v3_en&lang=en'}},
    'native_review':c['review'],'static_visual_review':'_internal/english_delivery270/final_visual_v3_review.md',
    'static_visual_scope':'45句激活字幕取样、V05局部8时点及V04/V06边界，57时点；未审连续动态。',
    'cover_review':'_internal/english_delivery270/cover_review.md','publishing_package':'publishing/manual_en/package.json',
    'listening_review':'pending_user_actual_feedback','known_audio_issue':['V17:bismuth_en','V19:bismuth_en'],
    'native_audio_clock_fix':'_internal/english_delivery270/native_audio_realignment.json',
    'audio_final_alignment':'_internal/english_delivery270/final_v26_audio_alignment.json',
    'locked':False,'published':False,'new_seedance_calls':0,'new_tts_calls':0,'codex_cover_images':1,'remote_asr_calls':5}
write(WORK/'delivery.json',delivery)
status=read(TOPIC/'production_status.json')
status.update(version='english270_v3_candidate',stage='english270_candidate_pending_actual_listening',active_language='en',active_followup=None,
    next='打开英文v3预览，实际听辨S6 st1与S6 st3的bismuth及整体角色音色、配乐；新封面和YouTube资料已备，收到用户反馈后处理或交付发布页。未锁片、未上传。')
status['english270'].update(delivery=delivery,static_visual_review='pass_limited_static_scope',actual_listening='pending_user_actual_feedback')
write(TOPIC/'production_status.json',status)
path=TOPIC.parent/'README.md'
rows=path.read_text(encoding='utf-8').splitlines()
for i,row in enumerate(rows):
    if row.startswith('| t21 |') and 'follow-up259' in row:
        rows[i]=row.rstrip(' |')+' follow-up270：英文YouTube候选v3（6分26.784秒）已完成V05英文标注、逐镜原音后期时钟修复、45句字幕实际ASR对齐及16:9封面，下载资料已核验；英文预览`previews/english270_v3_en/`，V17/V19 bismuth待实际听辨，未锁片、未上传。 |'
        break
path.write_text('\n'.join(rows)+'\n',encoding='utf-8')
print(c['sha256'])
