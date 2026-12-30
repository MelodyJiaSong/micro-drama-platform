from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.production_checklist import ProductionChecklist
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';rel=lambda p:p.relative_to(ROOT).as_posix()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
gate=ProductionChecklist();old=gate.load(P);gate.current(P,old)
source=read(R/'manifest.json')['tasks'][0];retry=read(R/'manifest.retry1.json')['tasks'][0]
for key in ['duration','target_duration','lines','images','voices','model_version','video_resolution','ratio']:assert source[key]==retry[key],key
assert retry['original_shot']=='v7_01' and retry['retry_of']=='87af52fb-c102-4803-bc2f-eff7d0a4d8ec'
preflight=read(R/'retry1_preflight.json');assert not preflight['blockers']
release={'operation':'retry visible v7_01 only','basis':'用户当前正片与剪辑授权；每镜最多重出两次，本次第1次修复','failed_candidate':'renders/production278/native/v7_01/video.mp4','failed_submit_id':retry['retry_of'],'exclude_failed_take_from_edit':True,'evidence':'pilot_v7_01.json','new_prompt_review':'retry1_preflight.json','changed':'只更正手机道具连续性和禁字，固定现实双人构图','unchanged':'原49句故事、同镜两句、声样、人物参考、7秒/720p/16:9','pending':'新原生结果实际检查，未代签输出通过'}
(R/'retry1_release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
inputs=list(old['inputs'])+[rel(R/'manifest.retry1.json'),rel(R/'retry_v7_01.txt')]
gate.bind(P,inputs)
for item,record in old['items'].items():
    assert record['status']=='complete'
    evidence=list(record['evidence']);note=record['note']
    if item in {'filming','release'}:
        evidence += [rel(R/'retry1_preflight.json'),rel(R/'manifest.retry1.json'),rel(R/'retry1_release.json')]
        note+=' 本轮追加v7_01已见视觉缺陷第1次局部修复；新提示经独立预检，旧失败条禁入剪，其余输入SHA已逐项核实不变，新输出仍待实际验收。'
    gate.complete(P,item,evidence,record['by'],note)
gate.gate(P);print('Versioned retry pack gated, unchanged story/audio evidence preserved explicitly')
