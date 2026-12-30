"""Index actual review evidence without rewriting old failed rounds or ticking for reviewers."""
import hashlib
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
OUT = TOPIC / '_internal/reviews/visual2_pre_audio_acceptance.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


sources = {name: sha(TOPIC/name) for name in ['script.md', 'script.en.md']}
expected = {'script.md': '4e387a0712b27880344ce6f235fbb1aa9bf2f08f0e6e5394d689d68ce3f0ea40',
            'script.en.md': '3471609c8edd850525439814073d87f36e15760ce775f8f7e883f9c2dff445e2'}
assert sources == expected
records = []
for role, rel, result, mode in [
    ('voice_zh', '_internal/reviews/visual2_lines_r3/work/voice_zh__a/resumed_issue_closure.json', 'l18必改闭合；l06保留minor', '原第三轮审稿人局部闭合，非第四轮'),
    ('voice_en', '_internal/reviews/visual2_lines_r3/work/voice_en__a/resumed_issue_closure.json', 'l20必改闭合；l08保留minor', '原第三轮审稿人局部闭合，非第四轮'),
    ('screen_zh', '_internal/reviews/visual2_lines_r3/work/screen_zh__a/resumed_item_closure.json', '撤回缺失水母误报，P2=2；高压标注保留minor', '原第三轮审稿人局部重评；旧报告保留'),
    ('screen_en', '_internal/reviews/visual2_lines_r3/reports/screen_en__a.md', 'P1至P6与R均为3；沿用未变图文证据', '原第三轮全量报告；未对最终字幕或实录音频签发通过'),
    ('lin', '_internal/reviews/visual2_roles/lin_resumed_recheck.json', '21句，两处局部复核通过', '人物本人复核；旧盲审证据与本次更改分开'),
    ('kai', '_internal/reviews/visual2_roles/kai_resumed_recheck.json', '15句及相邻回答复核通过', '人物本人复核；Kai台词未改'),
    ('static', '_internal/reviews/visual2_static/recheck1.json', '图文切换与R08仰视构图两项闭合', '原独立审稿人指定范围回看'),
    ('terrain_orbit', '_internal/reviews/visual2_static/orbit_recheck.json', '双语开中末6帧限定范围可用，0 blocker', '原独立审稿人核对数据模型及标注；非连续播放验收'),
    ('cold_story', '_internal/reviews/visual2_cold_story/receipt.json', '双语6场26镜完整冷看通过，0 blocker', '独立上下文完整故事及静帧，未审动态与音频'),
    ('science_delta', '_internal/reviews/visual2_fact_delta/recheck1.json', 'VIS02证据限定已改，旧B1关闭', '独立科学限定复核，非最终整片审查'),
]:
    path = TOPIC / rel
    assert path.is_file(), path
    records.append({'item': role, 'evidence': rel, 'sha256': sha(path), 'conclusion': result, 'basis': mode})
OUT.write_text(json.dumps({'version': 'visual-v2-resumed-local-closure', 'source_sha256': sources,
    'compiled_by': 'Codex coordinator; index only, not independent review',
    'formal_round_3_original_outcome': 'failed before the bounded local corrections; original reports and ticks preserved',
    'new_full_review_round': False, 'evidence': records,
    'scope': '当前双语文字与指定静帧可进入整集试听；不是动态、字幕、实际声音或锁片验收。',
    'still_pending': ['实际音频回听与用户当前版本听审', '字幕净空与真实停留', '动态动作、连续性及Seedance效果', '人工剪辑批准'],
    'minor_retained': ['中文l06往下略重复', '英文l08单复数用法', '中文适应高压标注可更精确', '地图重复可能拖慢节奏'],
    'native_dispatch_limit': '部分早轮原生任务的final-reply归档未在中断前完成；独立报告与原始打勾保留。此索引不补造原回复，不代审稿人tick。',
    'user_listened': False, 'paid_video_submitted': False}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('Indexed', len(records), 'real evidence files; no old scores changed; no listening approval recorded')
