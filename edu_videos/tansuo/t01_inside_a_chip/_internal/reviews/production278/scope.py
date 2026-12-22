from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hold=read(P/'production_hold.json');write(R/'prior_hold276.json',hold)
hold.update(active=False,followup='edu_videos 278',reason='用户已认可当前精简版并明确要求Seedance出正片及剪辑交付；仍须当前九项前置清单齐备才能提交。未表示动态片/口型/锁片通过。',scope='当前中文26镜49句；16:9 720p Seedance2.5原生音画，先代表镜后整片；修复一张多余手臂参考，不更改台词或已认可的参考配音。')
hold['evidence'].update(user_quote='好了开始你的seedance出正片吧，剪辑好了发给我看',audio_listening='accepted_by_current_user_instruction',generation_authorization='_internal/reviews/production278/authorization.json')
write(P/'production_hold.json',hold)
manifest=read(R/'manifest.json')
write(R/'production_brief.json',{'followup':278,'audience':'好奇且没有专业背景的普通观众与学生','vision':'跟两个人进入同一颗手机处理芯片，看清小开关、连接线和功能分工，能用日常语言解释为何能玩游戏、拍照，以及为什么难造。','scope':manifest['scope'],'languages_submitted':['zh'],'en':'对照稿保留但本轮不生成英文，避免未听审的语言进入本次生成。','native_audio':'每个角色用原Seedance建立声样，同镜原生对白和嘴型。无BGM；不把参考预览TTS拼入正片。','rendering':'代码叠加科学标签、比例尺与步骤；使用当前revision276/annotations.py，不使用历史overlay_plan_v7.json。纯结构镜头允许人物画外对话。','pilot':['v7_01','v7_10','v7_21'],'draft_choice':'按用户出正片授权直接做720p可用候选，先验代表镜，不先花费生成另套低清全片。生成后仍进行镜头验收，最终交用户看剪辑，未锁片。','gate':'九项当前证据全部齐备才提交，未审不冒充通过。','audio_approval':'当前用户好了并要求开始正片，作为对已交付reference276整段音频候选的认可；不伪造代理真实听审。','method':'当前输入分镜动画没有连续人物运动，独立观众按播放次序查看实际编码输出的所有对白、镜头边界与注释状态，字幕与播放器同刻一致；不能称连续实播或听感验收。','shot_pack':'六模块shot_pack工具要求prompts.json，本期原生教学资料不适用，运行报缺prompts.json。专用manifest绑定26镜prompt和所有参考SHA；不能称标准shot_pack通过。','source_hashes':manifest['inputs'],'annotation_source_sha256':sha(P/'_internal/reviews/revision276/annotations.py'),'repair_evidence':'facts_assets.addendum278.json'})
print('Current audio approval and Seedance authorization recorded; dynamic QC not signed')
