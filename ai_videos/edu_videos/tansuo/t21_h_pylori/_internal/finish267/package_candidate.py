from __future__ import annotations
import hashlib
import json
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
WORK=TOPIC/'_internal/finish267'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
t=read(WORK/'production_timeline.json')
checked=read(WORK/'verification/zh/summary.json')
assert checked['video_sha256']==t['final_sha256']
video=TOPIC/t['final']
assert hashlib.sha256(video.read_bytes()).hexdigest()==t['final_sha256']
preview_path=TOPIC/'previews/finish267_zh/preview.json'
preview=read(preview_path)
preview.update(title='探索 · 胃 t21 · 中文修复候选267',status='finish267_candidate_pending_actual_voice_listening_not_locked')
preview['languages'][1]['preview']='ai_videos/edu_videos/tansuo/t21_h_pylori/previews/revision259_en/preview.en.json'
preview['notes']=[{'title':'本次修复', 'items':[
 'S1 st1沿用用户已听过并确认无问题的原生片源；S2 st2第二次原生生成，参考改为相邻V03里林的实际原声。',
 'V04远程ASR识别碳酸氢盐；ASR不证明音色相同，仍待实际试听。',
 '上方后期标题已撤，大字幕60px保留；V26画面内错字仅在原字出现期间覆盖修正。',
 '复用原配乐，保持压低与对白自动避让；实际混音响度、静音片尾和连续30fps已机检。',
 '未锁片、未上传平台；新音色、配乐实际听感及动态音画关系未冒记通过。']}]
for item in preview['items']:
    key=item['title'].split(' · ')[0]
    item['note']='S1 st1原生片源用户实际听审通过。' if key=='V01' else ('第二次原生修复，邻镜林原声参考；待实际试听音色。' if key=='V04' else '保留既有片源；本次静态和机检结果不代替实际动态音画审查。')
write(preview_path,preview)
old=read(TOPIC/'_internal/revision259/delivery.json')
files={'zh':{'file':t['final'],'timeline':'_internal/finish267/production_timeline.json','sha256':t['final_sha256'],'duration_seconds':t['final_duration'],'bytes':video.stat().st_size,'preview_url':'http://127.0.0.1:5174/episode-preview?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori%2Fpreviews%2Ffinish267_zh'},'en':old['files']['en']}
delivery={'followups':[267,268],'version':'finish267','files':files,'listening_review':'pending_user_actual_feedback','locked':False,'published':False,'accepted_listening':{'V01':'用户原话：s1 st1没问题；仅覆盖该镜259所用原生片源。'},'known_audio_issue':'V04第二次修复已完成，实际音色需确认；铋剂等既有ASR疑点保留，未把转写当听审通过。','music_technical_check':'_internal/finish267/audio_machine_check.json','native_review':'_internal/reviews/native_media/zh-840343198913/package.json','new_native_generation_credits':160,'video_task':'20ae8ec5-d070-474b-b7d9-015363e29d37','cover_review':'_internal/finish267/independent_cover_v26.md','visual_review':'_internal/finish267/independent_final_visual.md'}
write(WORK/'delivery.json',delivery)
status=read(TOPIC/'production_status.json')
for n in (267,268):
    if n not in status['related_followups']:status['related_followups'].append(n)
status.update(active_followup=268,stage='finish267_candidate_pending_actual_voice_listening_not_locked',next='试听finish267中文整片S2 st1–st3，确认V04音色、碳酸氢盐读音和背景音乐后再给publish链接；未锁片、未上传。')
status['finish267_delivery']=delivery
write(TOPIC/'production_status.json',status)
previous=read(WORK/'final_candidate.json')
previous.update(superseded=True,superseded_by=t['final'],reason='初始V26黑条区间过长，且尚未含V04第二次原生修复；不得交付此初始候选。')
write(WORK/'final_candidate.json',previous)
print(t['final_sha256'])
