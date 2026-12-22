from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.production_checklist import ProductionChecklist
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
rel=lambda p:p.relative_to(ROOT).as_posix()
brief=json.loads((R/'production_brief.json').read_text(encoding='utf8'))
brief['pilot']=['v7_01','v7_14','v7_23']
brief['pilot_reason']='保留本期pronunciation.json中文代表镜v7_14/v7_23，增加开场双人短对话；旧目录只作历史，当前native输出须另审，不借旧试片签名。'
(R/'production_brief.json').write_text(json.dumps(brief,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
gate=ProductionChecklist()
inputs=[P/'script.md',P/'script.en.md',P/'storyboard/plan_v7.json',P/'storyboard/storyboard.json',P/'storyboard/science_overlays.json',P/'claims.json',P/'science_contract.md',P/'production_hold.json',R/'manifest.json',R/'input_timeline.json',R/'production_brief.json',P/'audio/reference276/preview.m4a']
inputs=[p for p in inputs if p.is_file()]
gate.bind(P,[rel(p) for p in inputs])
rows={
'vision':([R/'production_brief.json',R/'film_preflight.json'],'Codex 主代理 + 独立拍摄预检','普通观众；只探索同一颗芯片；中文26镜49句，当前来源版本和片内/片外范围明确。'),
'dialogue':([P/'dialogue_review.json',P/'_internal/reviews/revision276/spoken.final.json',P/'_internal/reviews/revision276/lin_role.final.json',P/'_internal/reviews/revision276/kai_role.final.json'],'Codex 独立逐角色及整段口语审稿人','当前双语49句指纹和覆盖已验证，本次只生成用户认可的中文音轨。'),
'truth':([R/'facts_assets.json',R/'facts_assets.addendum278.json'],'Codex 独立事实/资产审稿人','当前49句科学边界无重大事实错误；15张原首图及修复图已实际独立查看；旧图三手已修复，不把放大示意称真实版图。'),
'filming':([R/'film_preflight.json',R/'manifest.json'],'Codex 独立拍摄/Prompt审稿人','26镜49句唯一映射、时长和参考SHA通过，原生人物与后期说明图分离；结构镜为画外对白。'),
'assets':([R/'facts_assets.json',R/'facts_assets.addendum278.json',R/'film_preflight.json',R/'authorization.json'],'Codex 独立资产审稿人 + 用户当前音频认可','人物/场景/声样源及引用一致，修复后每人正常两臂；原Seedance声样已核文件与出处，未伪称代理听感通过。当前预览声线由用户认可，原生片声音仍待出片审。'),
'audio':([R/'authorization.json',R/'production_brief.json'],'用户当前明确指令','好了开始你的seedance出正片吧，剪辑好了发给我看：据当前上下文记录为对最后精简版reference276整集音频的认可；这是用户认可，不是代理实际听审。'),
}
for key,(evidence,by,note) in rows.items():gate.complete(P,key,[rel(p) for p in evidence],by,note)
print('6 evidence-backed items complete; story/audience/release await current cold review')
