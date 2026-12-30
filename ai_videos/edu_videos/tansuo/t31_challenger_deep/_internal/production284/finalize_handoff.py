"""Record the concrete local audition handoff, leaving paid-film gates open."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[6]
TOPIC = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from tools.production_checklist import ProductionChecklist, ChecklistError


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def put(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


audio = read(WORK/'audio_verification.json')['results']
reels = {lang:read(TOPIC/f'previews/animatic_v2_{lang}/receipt.json') for lang in ['zh','en']}
durations = {lang:f"{int(reels[lang]['duration'])//60}分{int(reels[lang]['duration'])%60:02}秒" for lang in reels}
rel = TOPIC.relative_to(ROOT).as_posix()
urls = {lang:f"http://127.0.0.1:5174/episode-preview?path={rel.replace('/', '%2F')}%2Fpreviews%2Fanimatic_v2_{lang}" for lang in reels}
status = read(TOPIC/'production_status.json')
status.update({'followup':286,'stage':'local_animatic_v2_ready_for_user_listening',
    'audio_review':'current_bilingual_audio_generated_user_listening_pending',
    'video':'local_animatic_only; Seedance_not_submitted', 'locked':False,'updated':'2026-12-07',
    'current_scripts':{name:sha(TOPIC/name) for name in ['script.md','script.en.md']},
    'local_previews':{lang:{'url':urls[lang],'duration':reels[lang]['duration'],'sha256':reels[lang]['video_sha256']} for lang in reels},
    'notes':['26镜36句双语试听已生成；音轨按当前脚本文字和人物顺序完整对齐。',
             '已有明确Seedance授权，尚未提交收费视频；当前本地静帧预演不能视为Seedance成片或锁片验收。',
             '海景、水母、鱼与海床参考已备；R19为ETOPO2022区域栅格生成的本地12秒三维巡游，纵向放大3倍，非实时声呐。',
             '原第三轮报告与分数保留，剩余两句由原审稿人局部闭合；静帧范围和独立冷看已审，实际音频回听、远程ASR及用户听审未完成。']})
put(TOPIC/'production_status.json',status)
readme = (TOPIC/'README.md').read_text(encoding='utf-8')
start = readme.index('## 本期入口')
readme = readme[:start]+f'''## 本期入口

- [中文整集分镜预演]({urls['zh']}) · {durations['zh']}；[English]({urls['en']}) · {durations['en']}。本机访问，带场／镜进度条。
- 当前版本：26镜、每语36句；静帧分镜＋本地三维地形巡游＋AI试听配音，尚无Seedance动态镜头。供审故事、节奏、发音与接话。
- [研究精华](research.md)：基础研究与独立核查；[制作方案](beats.md)：海景、动物行为与声呐三维测绘。
- 视觉参考：[上层海景](assets/concepts/ocean_visual_v2.png)、[深海水母](assets/concepts/jelly_visual_v2.png)、[鱼腹视角](assets/concepts/lanternfish_below_v2.png)。动物部分当前为AI静帧重建。
- R19三维巡游据ETOPO2022区域栅格制作，显示纵向放大3倍；不是现场实时扫描，也不把格网最低值当作挑战者深渊精确极值。

请听完整集当前版本后反馈发音、接话、停顿及需要修改的时间点。已有Seedance生成授权；依据[教学视频规则](../../README.md)，用户听过并同意当前整集音频后才提交收费动态镜头。

原三轮审查报告保留；本次两句由原审稿人局部闭合，没有启动第四轮。独立冷看与指定静帧审查已完成；真实动物动作、海水运动、Seedance特效、口型和成片字幕仍待动态阶段验收。音轨已做完整性与解码机检，未做远程ASR或实际回听，不冒记听审通过。详细证据、请求记录和版本状态在`_internal/`；本地预演尚未锁片。
'''
(TOPIC/'README.md').write_text(readme,encoding='utf-8')
asset_paths = [TOPIC/'assets/characters/kai/turnaround_v1.png',WORK/'bathymetry/prepared.json',WORK/'bathymetry/orbit_receipt.json']
for who in ['lin','kai']:
    asset_paths += [ROOT/f'ai_videos/edu_videos/tansuo/_shared/cast/{who}/{name}' for name in ['portrait.png','turnaround.png','turntable.mp4','reference_12s.wav','voice.json']]
assert all(p.is_file() for p in asset_paths)
put(WORK/'asset_readiness.json',{'scope':'拍摄前身份、服装、原声参考和地形输入齐备；不是生成后连续性验收',
    'assets':{p.relative_to(ROOT).as_posix():sha(p) for p in asset_paths},
    'sound_preview_is_final_reference':False,'current_kai_wardrobe':'本期utility服装三视图与舱内静帧；原转台用于身份与本人原声，不据旧衣服覆盖本期服装'})
inputs = [TOPIC/n for n in ['README.md','script.md','script.en.md','storyboard/storyboard.json','audio/preview_manifest.json','audio/preview_manifest.en.json']]
inputs += [TOPIC/f'audio/preview/visual-v2/{folder}timeline.json' for folder in ['','en/']]
check = ProductionChecklist(ROOT)
check.bind(TOPIC,[p.relative_to(ROOT).as_posix() for p in inputs])
evidence = TOPIC/'_internal/reviews/visual2_pre_audio_acceptance.json'
items = {
    'vision':([TOPIC/'README.md',TOPIC/'beats.md'],'主代理依据用户海景、动物与立体测绘要求核对当前Vision与26镜方案。'),
    'story':([TOPIC/'_internal/reviews/visual2_cold_story/receipt.json'],'独立完整冷看双语6场26镜，目标、因果、转场与结尾无blocker。'),
    'dialogue':([evidence,TOPIC/'dialogue_review.json'],'双语逐角色与原审稿人局部闭合；不把文字审查当实际听审。'),
    'audience':([TOPIC/'_internal/reviews/visual2_cold_story/receipt.json'],'独立上下文完整冷看通过，愿看到最深处寻找生命；地图重复保留为节奏提醒。'),
    'truth':([evidence,WORK/'bathymetry/prepared.json',TOPIC/'_internal/reviews/visual2_fact_delta/recheck1.json'],'沿用基础事实核查及VIS限定复核，模型源与放大比例清楚；不是动态成片科学验收。'),
    'filming':([TOPIC/'_internal/reviews/visual2_static/recheck1.json',TOPIC/'_internal/reviews/visual2_static/orbit_recheck.json',WORK/'audio_verification.json'],'指定静帧图文和R08仰视问题闭合；R19本地模型标注可读；动态动作与真实切点出片后再审。'),
    'assets':([WORK/'asset_readiness.json'],'人物身份、服装、本人建立视频原声及数据模型输入存在并绑定SHA；试听音色不作正片reference。')}
for item,(paths,note) in items.items():
    check.complete(TOPIC,item,[p.relative_to(ROOT).as_posix() for p in paths], 'Codex协调核证，独立审稿人见证据',note)
try:
    check.gate(TOPIC)
    raise RuntimeError('Unexpected paid video clearance without actual user listening')
except ChecklistError as error:
    pending = str(error)
put(WORK/'handoff_receipt.json',{'followup':286,'urls':urls,'durations':durations,'audio_machine_checks':audio,
    'local_free_video_basis':'用户AGENTS明确允许不扣积分的本地视频代理直接出；CONVENTIONS.md出图与出片授权及整集试听条款明确本地视频不用等。',
    'production_checklist_complete':list(items),'pending_paid_video_gate':pending,
    'user_listened':False,'seedance_submitted':False,'locked':False})
print(json.dumps({'previews':urls,'duration':durations,'paid_gate':pending},ensure_ascii=False,indent=2))
