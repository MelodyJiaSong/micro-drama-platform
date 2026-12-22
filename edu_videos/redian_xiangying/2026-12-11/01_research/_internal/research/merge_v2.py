from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parents[2]
ROOT = next(p for p in BASE.parents if (p / 'AGENTS.md').is_file())
INTERNAL = BASE / '_internal'

def read(name):
    return json.loads((INTERNAL / name).read_text(encoding='utf-8'))

def write(name, value):
    path = INTERNAL / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def jsonl(name):
    return [json.loads(line) for line in (INTERNAL / name).read_text(encoding='utf-8').splitlines() if line]

payload = read('research/v2_payload.json')
topics, metrics, state = read('topics.json'), read('metrics.json'), read('state.json')
assert state['daily_version'] == 1, 'Already merged or concurrent edit; inspect before retry'
for path, digest in state['output_sha256'].items():
    assert sha(ROOT / path) == digest, f'Concurrent edit: {path}'
write('research/history/v1_snapshot.json', {'report': (BASE / 'report.md').read_text(encoding='utf-8'), 'topics': topics, 'metrics': metrics, 'state': state})
discoveries, queries = jsonl('discoveries.jsonl'), jsonl('search_log.jsonl')
by_url = {d['url']: d for d in discoveries}
next_id = max(int(d['id'][1:]) for d in discoveries) + 1
new_count = 0
for incoming in payload['discoveries']:
    if incoming['url'] not in by_url:
        incoming = dict(incoming, schema_version=1, id=f'D{next_id:03d}', run_id=payload['run_id'], triage='raw_unverified')
        next_id += 1
        new_count += 1
        discoveries.append(incoming)
        by_url[incoming['url']] = incoming
    else:
        old = by_url[incoming['url']]
        old['query_ids'] = list(dict.fromkeys(old['query_ids'] + incoming['query_ids']))
        old['access_history'].extend(incoming['access_history'])
queries.extend(payload['queries'])
for filename, rows in [('discoveries.jsonl', discoveries), ('search_log.jsonl', queries)]:
    (INTERNAL / filename).write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')
calls_doc = read('research/calls.json')
calls_doc['calls'].extend(payload['calls'])
write('research/calls.json', calls_doc)

rejected = ['H01', 'H11', 'H03', 'H02']
for old in topics['topics']:
    if old['selection_status'] == 'shortlisted':
        old['selection_history'] = [{'daily_version': 1, 'selection_status': 'shortlisted', 'reason': old['selection_reason']}]
        old['selection_status'] = 'watch'
        old['selection_reason'] = '本轮供选视图由五个新题替代；保留事实与观测，不继续推荐。'
        old['user_rejected_recommendation'] = old['id'] in rejected
        old['withdrawal_reason'] = '用户认为上一轮展示的推荐不行；不推定长期领域禁令。' if old['id'] in rejected else '旧候选暂离当前推荐，不补造用户逐题否定。'

sources = {}
for key, item in payload['sources'].items():
    d = by_url[item['url']]
    sources[key] = dict(item, id=d['id'], title=d['title'], platform=item['url'].split('/')[2], discovery_id=d['id'], query_ids=d['query_ids'], origin_id=d['id'], fetched_at=payload['finished_at'], access_status=d['access_history'], role='事实或传播；见事件卡和观测引用')

for item in payload['new_topics']:
    t = dict(item)
    keys = list(dict.fromkeys(t['facts'] + t['heat']))
    t['sources'] = [sources[k] for k in keys]
    for index, observation in enumerate(t['observations'], 1):
        observation['id'] = f"{t['id']}O{index:02d}"
        observation['source_id'] = sources[observation.pop('key')]['id']
        observation.update(observed_at=payload['finished_at'], precision='as_displayed', method='third_party_search_index', note='单次样本；非72小时新增；不跨平台相加')
    facts = [sources[k]['id'] for k in t.pop('facts')]
    heat = [sources[k]['id'] for k in t.pop('heat')]
    t.update(schema_version=1, selection_status='shortlisted', selection_reason=t['recommendation_reason'], event_date=t['event_at'], initial_angles=t['angles'], long_term_question=t['enduring'], region_language=sorted({s['language'] for s in t['sources']}), proposed_questions_origin='作者拟议，不是网友问题样本')
    t['event_card'] = dict(window=payload['window'], event_at=t['event_at'], time_precision='date_only_or_unknown', actors=t['actors'], trigger_type=t.get('trigger', 'new_event'), new_action=t['summary'], difference_from_previous=t['change'], fact_source_ids=facts, heat_source_ids=heat, unverified=t['unknown'], readiness='可讨论候选；模块2先补所列关键材料，非制作定案')
    t['metrics'] = {
        'freshness': dict(type=t.get('trigger', 'new_event'), event_at=t['event_at'], basis=t['change'], content_age_hours=None, latest_attention_age_hours=None),
        'attention': dict(level=t['heat_level'], observation_ids=[o['id'] for o in t['observations']], reason='只有第三方单次或索引样本；无原平台实时数值' if t['observations'] else '有新论文与新闻覆盖，无可用平台热度数值，不称全网热'),
        'momentum': dict(status='unknown', delta=None, rate_per_hour=None, reason='没有同对象同口径两次可靠快照'),
        'breadth': dict(direct_platform_count=0, indirect_platforms=sorted({o['platform'] for o in t['observations']}), language_evidence=t['region_language'], source_ids=[s['id'] for s in t['sources']], origin_ids=[s['origin_id'] for s in t['sources']], note='只计本题实际样本；原告文件、媒体转载与独立讨论分开'),
        'evidence_quality': dict(confidence='高' if t['confidence'].startswith('高') else '中', confidence_detail=t['confidence'], fact_primary_source_ids=[s['id'] for s in t['sources'] if s['is_primary']], source_ids=facts, unknown=t['unknown']),
        'audience_fit': dict(zh=t['zh'], en=t['en'], reason=t['pitch'], source_ids=facts, comment_sample_size=0, comment_sampling='未采样；不把拟议问题当真实受众提问'),
        'depth': dict(level=t['depth'], reason=t['enduring'], source_ids=facts),
        'distinctiveness': dict(level='unknown', sample_count=len(t['sources']), sample_source_ids=[s['id'] for s in t['sources']], reason='已见同类报道，未做系统竞品比较，不能声称独家'),
        'visual_feasibility': dict(level=t['visual'], source_ids=facts, downloaded=False, reason='文件、报道截图、日历或研究图版线索；尚未下载和逐项验收媒体'),
        'production_window': dict(difficulty=t['difficulty'], remaining_heat_hours=None, reason=t['first_check'], source_ids=facts)
    }
    t['material_leads'] = [dict(source_id=s['id'], url=s['url'], status='link_only_not_downloaded_or_media_reviewed') for s in t['sources'] if s['id'] in facts]
    topics['topics'].append(t)

for other in payload['other_topics']:
    d = by_url[other['url']]
    topics['topics'].append(dict(schema_version=1, id=other['id'], title=other['title'], selection_status=other['status'], selection_reason=other['reason'], event_date=None, summary=other['reason'], sources=[dict(id=d['id'], url=d['url'], title=d['title'], discovery_id=d['id'], query_ids=d['query_ids'], origin_id=d['id'], fetched_at=payload['finished_at'], retrieval='search_index', publisher=d['url'].split('/')[2], language='mixed', region='unknown', event_at=None, published_at=None, role='观察线索', access_status=d['access_history'])], observations=[], event_card=dict(window=payload['window'], event_at=None, fact_source_ids=[d['id']], heat_source_ids=[], unverified=other['reason'], readiness='不交制作'), metrics={name:dict(level='unknown', value=None, reason=other['reason']) for name in ['freshness','attention','momentum','breadth','evidence_quality','audience_fit','depth','distinctiveness','visual_feasibility','production_window']}))

topics.update(daily_version=2, run_id=payload['run_id'], window=payload['window'], observed_until=payload['finished_at'], current_recommendation_ids=['H20','H23','H19','H21','H22'])
write('topics.json', topics)
selected = [t for t in topics['topics'] if t['selection_status'] == 'shortlisted']
counts = {status: sum(t['selection_status'] == status for t in topics['topics']) for status in ['shortlisted','watch','excluded']}
metrics['history_versions'] = [{'daily_version': 1, 'counts': metrics['counts'], 'window': metrics['window'], 'path': '_internal/research/history/v1_snapshot.json'}]
metrics.update(daily_version=2, run_id=payload['run_id'], window=payload['window'], finished_at=payload['finished_at'])
metrics['counts'] = dict(web_calls=len(calls_doc['calls']), query_actions=len(queries), by_operation={op:sum(q['operation']==op for q in queries) for op in ['search_query','open','find','click']}, unique_discovery_urls=len(discoveries), editorially_evaluated_topics=len(topics['topics']), **counts)
metrics['delta'] = dict(new_discoveries=new_count, new_evaluated_topics=9, new_queries=len(payload['queries']), web_calls=len(payload['calls']), prior_runs=1, scope='五题定点补查；没有重做全平台扫榜')
metrics['funnel'] = dict(raw_discovery_urls=len(discoveries), evaluated_clusters=len(topics['topics']), **{status+'_ids':[t['id'] for t in topics['topics'] if t['selection_status']==status] for status in counts}, note='未逐条核验原始发现；不是全网事件数量')
metrics['freshness_and_missing'] = dict(current_shortlist_ids=[t['id'] for t in selected], momentum_computable_ids=[], direct_platform_numeric_confirmed_ids=[], attention_numeric_unknown_ids=[t['id'] for t in selected if not t['observations']], original_event_day_unknown_ids=['H21'], current_run_comment_sampled_ids=[], distinctiveness_unknown_ids=[t['id'] for t in selected], topic_metrics_location='topics.json')
metrics['coverage']['note_current_run'] = '9/9尝试、8/9有效是v1全扫结果；v2只定点补证，未刷新所有榜。当前TikTok仍不足。'
metrics['recommendations'] = dict(editorial_order=['H20','H23','H19','H21','H22'], selection_objective='先比较实质新发现、冲突和画面；五题都供用户选，不自动开模块2', user_rejected_prior_recommendations=rejected)
metrics['quality']['supplement_limitations'] = ['本轮未新增评论采样或原平台完整热榜', '大象题只有新闻与学术传播证据，热度未知', 'TIME标题与正文内容异常，不采用年度人物反差', '诉状抽取部分页有缺口，不将媒体认否转述冒充已逐页核实', '其他候选关键材料见事件卡']
write('metrics.json', metrics)

state.update(daily_version=2, run_count=2, updated_at=datetime.now(timezone.utc).isoformat(), status='partial', followup=289)
state['runs'].append(dict(run_id=payload['run_id'], started_at=payload['started_at'], finished_at=payload['finished_at'], window=payload['window'], web_call_count=len(payload['calls']), query_action_count=len(payload['queries']), scope='五个新topic补查'))
state['user_feedback'] = [dict(followup=289, rejected_recommendation_ids=rejected, original_utterance='这些都不太行，继续找5个topic', scope='上一轮展示的推荐；不推定全系列领域禁令', old_candidates_withdrawn_from_current_view=True)]
state['next_action'] = '交付H19—H23五个新候选，等待用户选题；未开模块2/3。'
state['memory_recall_v2'] = dict(receipt_id='3b286d4f38f84790', match_count=0, status='completed')
state['artifact_checks'] = 'v2_pending_validation'
state['blockers'] = ['TikTok仍缺可靠窗口趋势；本次为定点补查，原平台实时指标未核', '具体选题原文、回应或媒体仍有模块2补证项，见每题事件卡']
write('state.json', state)
print(json.dumps(dict(passed=True, daily_version=2, counts=metrics['counts'], delta=metrics['delta']), ensure_ascii=True))
