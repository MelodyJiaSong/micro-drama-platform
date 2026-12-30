from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.production_checklist import ProductionChecklist
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';rel=lambda p:p.relative_to(ROOT).as_posix()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
cold=read(R/'cold_sequence.json');add=read(R/'cold_sequence.addendum.json');decision=read(R/'pregen_scope_decision.json')
assert not cold['blockers'] and not add['new_blockers']
# Independent reviewer explicitly signs pre-generation story/comprehension scope;
# original limited/unreviewed playback reports remain unchanged and visible.
evidence=[R/'cold_sequence.json',R/'cold_sequence.addendum.json',R/'pregen_scope_decision.json',R/'visual_state_coverage.json']
gate=ProductionChecklist();gate.current(P,gate.load(P))
gate.complete(P,'story',[rel(p) for p in evidence],'Codex 独立顺序观众','当前出片前完整故事静音理解通过；40页按序实际看、每场先复述，补看长字幕和遗漏状态。全片因果与场间承接不靠作者解释；保留两处轻微节奏意见，不改用户认可的台词。不是连续实播或未来动态成片验收。')
gate.complete(P,'audience',[rel(p) for p in evidence],'Codex 独立顺序观众','独立审稿人在pregen_scope_decision明确签当前出片前完整故事的静音理解与观看意愿。当前输入是静态分镜动画，采用实际编码输出顺序状态覆盖；未听音、非连续播放、实时阅读压力及未来原生动态片仍未审，不将其签为成片通过。')
release={'user_quote':'好了开始你的seedance出正片吧，剪辑好了发给我看','pre_generation_blockers':[],'current_scope':'49句26镜中文，Seedance2.5 720p 16:9，原角色原生声样，先v7_01/v7_14/v7_23代表镜再整集；无音乐；正片剪辑候选，不锁片','method_decision':'按用户当前AGENTS方法选择原则，用实际分镜动画的顺序解码状态覆盖完成出片前视觉故事审；不是源故事板文字审，也不冒认实时实播/听觉/动态片QC。独立审稿人另行明确签署该出片前范围；保留原未审回执。','pending_post_generation':['实际动态结构与肢体','原生对白远程ASR与实际听感边界','口型和跨镜连续性','实际剪辑时间轴','独立整片检查','用户剪辑确认/锁片']}
(R/'release.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
gate.complete(P,'release',[rel(R/'release.json'),rel(R/'authorization.json'),rel(R/'manifest.json'),rel(R/'film_preflight.json'),rel(R/'facts_assets.addendum278.json'),rel(R/'pregen_scope_decision.json')],'用户授权 + Codex 资料核验','当前明确授权及认可已记录；生成前必改清零，26镜49句参数和引用版本一致。直接720p候选、先验代表镜，不替用户锁片。')
gate.gate(P);print('9 current pre-generation items complete; native generation gate PASS (post-generation QC remains pending)')
