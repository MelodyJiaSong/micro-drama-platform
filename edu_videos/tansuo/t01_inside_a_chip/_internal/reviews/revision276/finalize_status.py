from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[6]
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
R=P/'_internal/reviews/revision276'
read=lambda f:json.loads(f.read_text(encoding='utf8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
write=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
preview=read(P/'previews/review276_zh/preview.json');visual=read(R/'visual.final.json')
assert visual['status']=='complete' and not visual['blockers'] and visual['verdict'].startswith('pass')
frames=read(P/'renders/review276/storyboard_cut/frame_verification.json')
assert frames['passed'] and frames['count']==81 and frames['audio_pcm_equals_reference_prefix']
assert sha(ROOT/preview['video'])==preview['video_sha256']==frames['video_sha256']
run=read(P/'audio/reference276/run.json');assert len(run['jobs'])==49 and len(run['changed_lines'])==2 and len(run['reused_previous_lines'])==47
audio=read(R/'audio_verification.json');inherit=read(R/'asr_delta_inheritance.json')
assert inherit['current_audio_sha256']==audio['source_audio_sha256']==preview['source_audio_sha256']
assert all(row['same_voice_as_review274'] for row in inherit['proof'])
url='http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Freview276_zh'
old=read(P/'previews/review274_zh/preview.json');saved=old['duration']-preview['duration']
status=read(P/'production_status.json');status.update(followup=276,version=preview['version'],stage='重复分工说明已精简并更新分镜配音预览；用户听审和网页实播待完成',latest_preview=url,scenes=8,shots=26,zh_lines=49,en_lines=49,estimated_seconds_zh=preview['duration'])
status['current_scope']['shot']='all_v10_2_zh'
status['revision276'].update(status='local_revision_preview_ready_real_listening_and_UI_pending',version=preview['version'],video=preview['video'],video_sha256=preview['video_sha256'],source_audio=preview['source_audio'],source_audio_sha256=preview['source_audio_sha256'],duration_seconds=preview['duration'],seconds_shorter_than_274=saved,preview=url,timeline=preview['source_timeline'],frames='81 pass; 4 phase samples',asr_similarity=audio['similarity'],asr_differences=audio['differences'],asr_delta_inheritance='_internal/reviews/revision276/asr_delta_inheritance.json',browser='host_unavailable; HTTP/range/network_decode_verified_only',user_listening='pending',production_hold=True,locked=False,reviews={name:f'_internal/reviews/revision276/{name}.final.json'for name in ['concept','spoken','visual']})
write(P/'production_status.json',status)
hold=read(P/'production_hold.json');hold.update(reason='精简版已生成分镜配音候选；真实听感和网页实播未验，Seedance和锁片继续暂停。',scope='只改l44/l57、删l49/l50和v7_26；其他47句与单颗芯片边界说明保留。')
hold['evidence'].update(current_preview='previews/review276_zh/preview.json',audio_listening='pending_user_reference276',video_sha256=preview['video_sha256']);write(P/'production_hold.json',hold)
write(R/'resolution_tracker.json',{'followup':276,'changed':['l44','l57'],'deleted':['l49','l50'],'removed_shot':'v7_26','unchanged':47,'reviews':{name:{'file':f'{name}.final.json','sha256':sha(R/f'{name}.final.json')}for name in ['concept','spoken','visual']},'final_video_sha256':preview['video_sha256'],'duration':preview['duration'],'seconds_saved':saved,'remaining':'真实听感、网页实播/进度条点击、真人理解测验、英文配音、Seedance动态制作与锁片未验。'})
write(R/'verification_log.json',{'full_decode':'pass','81_frame_checks':'pass','AAC_source_match':True,'ASR_similarity':audio['similarity'],'ASR_delta':'same l41/l52 source wave as274, prior text-only assessment inherited; real listening pending','endpoint':'HTTP200/Range206/open-middle-end network frames match','browser':'host unavailable; no playback claim','character_dialogue':'current 49-line bilingual coverage/fingerprints pass','shot_pack':'not applicable to native edu preview; hold remains active'})
readme=ROOT/'edu_videos/tansuo/README.md';text=readme.read_text(encoding='utf8');oldrow=next(row for row in text.splitlines() if row.startswith('| t01 |'));newrow='| t01 | `t01_inside_a_chip/` | follow-up276：v10.2将重复分工说明压成两句，删除确认问答镜头；8场26镜49句，保留单颗芯片内外边界。中文分镜配音候选约5分51秒，入口 `previews/review276_zh`；局部文字/抽帧视觉复核通过，真实听感与网页实播待验，未锁片。详见 `production_status.json`。 |';readme.write_text(text.replace(oldrow,newrow),encoding='utf8')
render=read(P/'renders/review276/storyboard_cut/render_report.json');render.update(frame_verification_status='81_pass_plus_4_phase_samples',independent_visual_review='_internal/reviews/revision276/visual.final.json');write(P/'renders/review276/storyboard_cut/render_report.json',render)
print(json.dumps({'preview':url,'duration':preview['duration'],'seconds_saved':saved,'video_sha256':preview['video_sha256']},ensure_ascii=False))
