from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[6]
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
R=P/'_internal/reviews/revision274'
read=lambda f:json.loads(f.read_text(encoding='utf8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
write=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
preview=read(P/'previews/review274_zh/preview.json')
visual=read(R/'visual.final.json')
assert visual['status']=='complete' and not visual['blockers']
assert str(visual['verdict']).startswith('pass')
frames=read(P/'renders/review274/storyboard_cut/frame_verification.json')
assert frames['passed'] and frames['audio_pcm_equals_reference_prefix']
assert preview['video_sha256']==sha(ROOT/preview['video'])==frames['video_sha256']
audio=read(R/'audio_verification.json');delta=read(R/'asr_text_delta.json')
assert audio['source_audio_sha256']==preview['source_audio_sha256']==delta['source_audio_sha256']
assert audio['differences']==[{'operation':'delete','expected':'儿','actual':''},{'operation':'replace','expected':'了','actual':'啦'}]
assert all(not row['material_extra_content'] for row in delta['rows'])
url='http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Freview274_zh'
status=read(P/'production_status.json')
status.update(followup=274,version=preview['version'],stage='同块硅内功能与缓存边界修订已交付分镜配音候选；用户听审及网页实播待完成',latest_preview=url,estimated_seconds_zh=preview['duration'])
status['current_scope'].update(shot='all_v10_1_zh',model_version='reference_voice_and_native_annotations')
status['revision274'].update(status='reviewed_storyboard_voice_candidate_ui_and_real_listening_pending',
    video=preview['video'],video_sha256=preview['video_sha256'],duration_seconds=preview['duration'],
    preview=url,timeline=preview['source_timeline'],source_audio=preview['source_audio'],
    source_audio_sha256=preview['source_audio_sha256'],asr_similarity=audio['similarity'],
    asr_differences=audio['differences'],asr_text_delta_review='_internal/reviews/revision274/asr_text_delta.json',
    frames='84 match; 6 phase samples',browser='host_unavailable; HTTP/range/network_decode_verified_only',
    user_listening='pending',production_hold=True,seedance_generated=False,locked=False,
    reviews={name:f'_internal/reviews/revision274/{name}.final.json' for name in ['concept','spoken','visual']})
write(P/'production_status.json',status)
hold=read(P/'production_hold.json');hold.update(reason='本次片内/片外边界与非固定缓存路线修订已完成预览；用户真实听审、网页实播和动态制作未验，继续暂停Seedance与锁片。',scope='当前v10.1仅一颗手机处理芯片内的功能示意；15句新配音、36句原音复用与原生标注分镜剪辑。')
hold['evidence'].update(current_preview='previews/review274_zh/preview.json',audio_listening='pending_user_reference274',video_sha256=preview['video_sha256'])
write(P/'production_hold.json',hold)
tracker=read(R/'resolution_tracker.json');tracker['reviews']['visual']={'path':'visual.final.json','sha256':sha(R/'visual.final.json')};tracker['final_candidate']={'preview':url,'video_sha256':preview['video_sha256'],'duration':preview['duration'],'asr':audio,'browser':'not_tested_host_unavailable','user_listening':'pending'};tracker['remaining']='网页实播与进度条点击、真实听感、真人理解测试、Seedance动态制作与锁片未验。'
write(R/'resolution_tracker.json',tracker)
readme=ROOT/'edu_videos/tansuo/README.md';text=readme.read_text(encoding='utf8');old=next(row for row in text.splitlines() if row.startswith('| t01 |'));new='| t01 | `t01_inside_a_chip/` | follow-up274：v10.1明确同一块硅内的功能分工，区分片内缓存与通常位于片外的手机运行内存，并取消缓存必经路线的编号示意。中文整集分镜配音候选约6分11秒，入口 `previews/review274_zh`；15句重配、36句原音复用，概念/口语及实际抽帧视觉范围复核通过。转写仅有儿化和了/啦差异，真实听感与网页实播待验；production_hold有效，未生成新Seedance、未锁片。详见 `production_status.json`。 |';readme.write_text(text.replace(old,new),encoding='utf8')
render=read(P/'renders/review274/storyboard_cut/render_report.json');render.update(frame_verification_status='84_pass_plus_6_phase_samples',independent_visual_review='_internal/reviews/revision274/visual.final.json');write(P/'renders/review274/storyboard_cut/render_report.json',render)
write(R/'verification_log.json',{'current_video_sha256':preview['video_sha256'],'full_decode':'pass','frames':'84 pass; 6 phase samples','AAC_source_match':True,'ASR':'two minor text deltas; real listening pending','browser':'host unavailable; no UI playback claim','endpoint':'HTTP200/Range206/3 network-decoded frame samples match','character_dialogue':'current bilingual fingerprints and coverage pass','shot_pack':'not applicable to this native edu preview; Seedance packs not recompiled; hold active'})
print(json.dumps({'preview':url,'duration':preview['duration'],'video_sha256':preview['video_sha256']},ensure_ascii=False))
