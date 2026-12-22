"""Publish local candidate metadata after independent final-frame review."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[6]
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
R=P/'_internal/reviews/revision265'
read=lambda f:json.loads(f.read_text(encoding='utf8'))
write=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
preview=read(P/'previews/review265_zh/preview.json')
visual=read(R/'visual.final.json')
assert not visual.get('blockers')
assert visual.get('status')=='complete'
audio=read(R/'audio_verification.json')
assert audio['similarity']==1 and not audio['differences']
frames=read(P/'renders/review265/storyboard_cut/frame_verification.json')
assert frames['passed'] and frames['audio_pcm_equals_reference_prefix']
assert sha(ROOT/preview['video'])==preview['video_sha256']==frames['video_sha256']
url='http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Freview265_zh'
status=read(P/'production_status.json')
status.update(followup=265,version=preview['version'],stage='三审修订与分镜配音候选已交付；网页实播及用户听审待完成',
    latest_preview=url,estimated_seconds_zh=preview['duration'])
status['revision265'].update(status='reviewed_annotated_storyboard_candidate_ui_and_user_listening_pending',
    version=preview['version'],video=preview['video'],video_sha256=preview['video_sha256'],
    duration_seconds=preview['duration'],preview=url,source_audio=preview['source_audio'],
    source_audio_sha256=preview['source_audio_sha256'],timeline=preview['source_timeline'],
    audio_text_result='remote_ASR_exact_1332_characters',frame_check='84_of_84_match_plus_13_phase_samples',
    browser_result='not_tested_browser_host_unavailable; HTTP200/range206 and 3 network decoded frames match',
    user_listening='pending',production_hold=True,seedance_generated=False,locked=False)
status['revision265']['reviews'].update(concept='_internal/reviews/revision265/concept.final.r2.json',
    visual='_internal/reviews/revision265/visual.final.json')
status['revision261']['status']='historical_sources_superseded_by_revision265'
write(P/'production_status.json',status)
hold=read(P/'production_hold.json')
hold.update(reason='三审修订与整集标注分镜配音预览完成；用户真实听审和网页实播待完成，Seedance提交与锁片继续暂停。',
    scope='当前v10只探索一颗芯片，51句中文角色参考声样配音与原生标注分镜剪辑；不是Seedance动态成片。')
hold['evidence'].update(audio_listening='pending_user_reference265',current_preview='previews/review265_zh/preview.json',
    video_sha256=preview['video_sha256'])
write(P/'production_hold.json',hold)
tracker=read(R/'resolution_tracker.json')
tracker['reviews']['visual_final']={'file':'visual.final.json','sha256':sha(R/'visual.final.json')}
tracker['final_candidate']={'video_sha256':preview['video_sha256'],'duration':preview['duration'],'preview':url,
    'asr_similarity':1,'frame_checks':84,'browser':'not_tested_host_unavailable','user_listening':'pending'}
write(R/'resolution_tracker.json',tracker)
verification=read(R/'verification_log.json');verification['final_media']={
    'video_sha256':preview['video_sha256'],'full_decode':'pass','frame_checks':'84 pass',
    'audio_pcm_equals_reference_prefix':True,'remote_asr':'1332/1332 normalized characters; exact',
    'visual_review':'visual.final.json','endpoint':'endpoint_verification.json','browser_ui':'not_verified'}
write(R/'verification_log.json',verification)
readme=ROOT/'edu_videos/tansuo/README.md'
text=readme.read_text(encoding='utf8')
old=next(line for line in text.splitlines() if line.startswith('| t01 |'))
new='| t01 | `t01_inside_a_chip/` | follow-up265：v10用一次前进操作串起同一颗芯片内的判断、记位置、算画面，之后再对比拍照；改为通俗接话，8场27镜51句。概念与口语文字复核、实际标注分镜抽帧视觉复核通过；中文整集候选约5分44秒，入口 `previews/review265_zh`。实际配音远程转写与讲稿完全匹配；用户听感及网页实播待验，production_hold有效，未提交新Seedance、未锁片。详见 `production_status.json`。 |'
readme.write_text(text.replace(old,new),encoding='utf8')
report=read(P/'renders/review265/storyboard_cut/render_report.json')
report.update(frame_verification_status='84_pass_plus_13_phase_samples',independent_visual_review='_internal/reviews/revision265/visual.final.json')
write(P/'renders/review265/storyboard_cut/render_report.json',report)
print(json.dumps({'preview':url,'duration':preview['duration'],'video_sha256':preview['video_sha256']},ensure_ascii=False))
