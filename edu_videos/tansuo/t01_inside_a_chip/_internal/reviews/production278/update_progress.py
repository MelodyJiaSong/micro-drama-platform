from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
manifest=read(R/'manifest.json');ids=[t['shot']for t in manifest['tasks']];mapped={s:s for s in ids};mapped['v7_01']='v7_01_retry1'
collected=sum((P/'renders/production278/native'/mapped[s]/'video.mp4').exists()for s in ids)
analyzed=sum((P/'renders/production278/native'/mapped[s]/'analysis/analysis.json').exists()for s in ids)
selected=read(R/'take_selection.json').get('selected',0) if (R/'take_selection.json').exists() else 0
status=read(P/'production_status.json');status['stage']=f'Seedance原生候选已收{collected}/26镜，已核对{analyzed}镜对白；选条及剪辑进行中，未锁片'
status['revision278'].update(collected=collected,asr_analyzed=analyzed,selected_for_candidate=selected,selection='_internal/reviews/production278/take_selection.json',post_generation_qc='independent sampled take checks ongoing; real hearing/continuous playback not performed',audio_capability='_internal/reviews/production278/audio_capability_probe.json')
(P/'production_status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'collected':collected,'asr_analyzed':analyzed,'selected':selected,'total':26}))
