"""审查身份、版本和阶段的回归测试；测试夹具不代表真实审稿。"""
import json
from pathlib import Path

import pytest

from tools.hotspot_review_gate import HotspotReviewGate, HotspotReviewError, INPUTS, SCORES, CONCEPT_SCORES, sha


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding='utf-8')


@pytest.fixture
def packet(tmp_path):
    series = tmp_path / 'ai_videos/edu_videos/demo'
    owner = series / '2026-11-28/03_production/t04_event'
    owner.mkdir(parents=True)
    write(series / 'hotspot_tracking.json', {'workflow': 'hotspot-tracking'})
    paths = {'script_zh': owner / 'script.md', 'script_en': owner / 'script.en.md',
             'event_map': owner / 'production/event_map.json'}
    for key in {'event_contract', 'selling_points', 'storyboard', 'references', 'video', 'edit_timeline', 'subtitles'}:
        paths[key] = owner / f'_internal/{key}.json'
    for path in paths.values():
        write(path, {'fixture': True})
    for key in ['script_zh', 'script_en']:
        paths[key].write_text('- l01: fixture', encoding='utf-8')
    write(paths['storyboard'], {'shots': [{'key': 's1', 'line_ids': ['l01']}]})
    for key in ['references', 'subtitles']:
        actual = owner / f'_internal/{key}_actual.txt'
        actual.write_text('fixture', encoding='utf-8')
        write(paths[key], {'files': [{'path': actual.relative_to(tmp_path).as_posix(), 'sha256': sha(actual)}]})
    write(paths['event_contract'], {'event_id': 'E1', 'facts': [
        {'id': 'F1', 'current_event': True, 'sources': ['primary']}], 'selling_points': [
        {'id': 'SP1', 'fact_ids': ['F1'], 'asset_ids': ['M1']},
        {'id': 'SP2', 'fact_ids': ['F1'], 'asset_ids': ['M2']}]})
    write(paths['event_map'], {'event_id': 'E1', 'mappings': [
        {'point_id': p, 'fact_ids': ['F1'], 'line_ids': ['l01'], 'shot_ids': ['s1']} for p in ['SP1', 'SP2']]})
    data = {'schema_version': 1, 'author': '/root', 'runtime': 'codex',
            'inputs': {k: p.relative_to(tmp_path).as_posix() for k, p in paths.items()}, 'reviews': {}}
    for item, keys in INPUTS.items():
        role = item.split('.')[0]
        report = owner / f'reviews/{item}.md'
        write(report, {'fixture': True})
        reviewer = f'/root/{role}'
        data['reviews'][item] = {
            'reviewer': reviewer, 'attested_by': reviewer, 'runtime': 'codex', 'status': 'passed',
            'frozen_at': '2026-11-28T12:00:00Z', 'blockers': [],
            'scores': {k: 2 for k in SCORES[role]}, 'counterfactual': 'passed',
            'inputs': {k: {'path': data['inputs'][k], 'sha256': sha(paths[k])} for k in keys},
            'report': {'path': report.relative_to(tmp_path).as_posix(), 'sha256': sha(report)},
            'coverage': {'scope': 'actual_video', 'method': 'fixture', 'ranges': [[0, 10]], 'duration_seconds': 10,
                         'motion_reviewed': True, 'unverified': []}}
    state = owner / 'production/audience_reviews.json'
    write(state, data)
    return HotspotReviewGate(tmp_path), owner, data, state, paths


def test_current_three_independent_roles_allow_each_stage(packet):
    gate, owner, *_ = packet
    for stage in ['pre_audio', 'pre_video', 'delivery']:
        gate.check(owner / 'audio/lines/gen.json', stage)


def phone_packet(packet, size=(360, 640)):
    from PIL import Image
    gate, owner, data, state, paths = packet
    write(owner / 'production/state.json', {'require_phone_visual_review': True, 'phone_review_languages': ['zh']})
    image = owner / '_internal/phone.png'
    Image.new('RGB', size, 'white').save(image)
    manifest = owner / '_internal/phone_frames.json'
    image_ref = {'path': image.relative_to(gate.root).as_posix(), 'sha256': sha(image), 'language': 'zh', 'shot': 's1'}
    write(manifest, {'files': [image_ref]})
    data['inputs']['phone_frames'] = manifest.relative_to(gate.root).as_posix()
    review = data['reviews']['visual.design']
    review['inputs']['phone_frames'] = {'path': data['inputs']['phone_frames'], 'sha256': sha(manifest)}
    review['phone_review'] = {'size': [360, 640], 'method': 'synthetic contract test, not a real review',
                              'coverage': [{'language': 'zh', 'shot': 's1', 'path': image_ref['path'], 'observed': 'fixture only'}]}
    write(state, data)
    return gate, owner, data, state


def test_phone_review_contract_accepts_bound_complete_observations(packet):
    gate, owner, *_ = phone_packet(packet)
    gate.check(owner, 'pre_video')


def test_phone_required_rejects_native_only_old_pass(packet):
    gate, owner, *_ = packet
    write(owner / 'production/state.json', {'require_phone_visual_review': True})
    with pytest.raises(HotspotReviewError, match='手机'):
        gate.check(owner)


def test_native_dimensions_cannot_masquerade_as_phone_frame(packet):
    gate, owner, *_ = phone_packet(packet, (1080, 1920))
    with pytest.raises(HotspotReviewError, match='360×640'):
        gate.check(owner)


def test_phone_review_must_observe_every_shot(packet):
    gate, owner, data, state = phone_packet(packet)
    data['reviews']['visual.design']['phone_review']['coverage'] = []
    write(state, data)
    with pytest.raises(HotspotReviewError, match='全部镜头'):
        gate.check(owner)


def test_series_cannot_silently_reuse_legacy_three_review(packet):
    gate, owner, _, _, _ = packet
    write(owner.parents[2] / 'hotspot_tracking.json', {
        'workflow': 'hotspot-tracking', 'require_three_review_version': 2})
    with pytest.raises(HotspotReviewError, match='新版三审'):
        gate.check(owner)


def test_v2_concept_reviewer_does_not_have_to_review_topic_appeal(packet):
    gate, owner, data, state, _ = packet
    data['mechanism_version'] = 2
    for review in data['reviews'].values():
        review['mechanism_version'] = 2
    review = data['reviews']['content.script']
    review.pop('scores')
    review.pop('counterfactual')
    review['concept_scores'] = {key: 2 for key in CONCEPT_SCORES}
    review['inputs'] = {key: ref for key, ref in review['inputs'].items() if key in {'script_zh', 'script_en'}}
    write(state, data)
    gate.check(owner, 'pre_audio')


@pytest.mark.parametrize('defect', [None, 'old_review', 'missing_concept', 'insufficient_context'])
def test_v2_three_review_requires_current_scope_and_concept_clarity(packet, defect):
    gate, owner, data, state, paths = packet
    data['mechanism_version'] = 2
    for item, review in data['reviews'].items():
        review['mechanism_version'] = 2
        review['concept_scores'] = {key: 2 for key in CONCEPT_SCORES}
        if item == 'content.final':
            for key in ['script_zh', 'script_en', 'subtitles']:
                review['inputs'][key] = {'path': data['inputs'][key], 'sha256': sha(paths[key])}
    review = data['reviews']['content.script']
    if defect == 'old_review':
        del review['mechanism_version']
    elif defect == 'missing_concept':
        del review['concept_scores']
    elif defect == 'insufficient_context':
        review['concept_scores']['context_sufficiency'] = 1
    write(state, data)
    if defect:
        with pytest.raises(HotspotReviewError, match='当前三审|概念'):
            gate.check(owner, 'pre_audio')
    else:
        for stage in ['pre_audio', 'pre_video', 'delivery']:
            gate.check(owner, stage)


@pytest.mark.parametrize('item', ['language.zh', 'language.en', 'content.script', 'visual.design'])
def test_each_required_role_is_mandatory(packet, item):
    gate, owner, data, state, _ = packet
    del data['reviews'][item]
    write(state, data)
    with pytest.raises(HotspotReviewError, match='缺少'):
        gate.check(owner)


@pytest.mark.parametrize('change,match', [
    ('author', '作者不能'), ('shared_context', '三个独立'), ('runtime', '运行时'),
    ('score', '评分'), ('blocker', '必改'), ('attestation', '本人登记'),
    ('counterfactual', '替换测试'), ('pending', '未通过')])
def test_forged_or_incomplete_pass_does_not_allow(packet, change, match):
    gate, owner, data, state, _ = packet
    r = data['reviews']['content.script']
    if change == 'author': r['reviewer'] = r['attested_by'] = '/root'
    if change == 'shared_context': r['reviewer'] = r['attested_by'] = '/root/language'
    if change == 'runtime': r['runtime'] = 'kimi'
    if change == 'score': r['scores']['event_fit'] = 1
    if change == 'blocker': r['blockers'] = ['no event']
    if change == 'attestation': r['attested_by'] = '/root'
    if change == 'counterfactual': r['counterfactual'] = 'failed'
    if change == 'pending': r['status'] = 'pending'
    write(state, data)
    with pytest.raises(HotspotReviewError, match=match): gate.check(owner)


@pytest.mark.parametrize('key', ['script_zh', 'event_contract', 'storyboard', 'references', 'event_map'])
def test_changed_inputs_invalidate_only_current_pass(packet, key):
    gate, owner, _, _, paths = packet
    paths[key].write_text('changed', encoding='utf-8')
    with pytest.raises(HotspotReviewError, match='已变'): gate.check(owner)


def test_changed_report_invalidates_pass(packet):
    gate, owner, data, _, _ = packet
    gate.path(data['reviews']['content.script']['report']['path']).write_text('changed', encoding='utf-8')
    with pytest.raises(HotspotReviewError, match='已变'): gate.check(owner)


def test_changed_actual_reference_invalidates_manifest_pass(packet):
    gate, owner, _, _, _ = packet
    (owner / '_internal/references_actual.txt').write_text('new photo', encoding='utf-8')
    with pytest.raises(HotspotReviewError, match='已变'): gate.check(owner)


def test_event_mapping_cannot_reference_nonexistent_lines(packet):
    gate, owner, data, state, paths = packet
    mapping = json.loads(paths['event_map'].read_text())
    mapping['mappings'][0]['line_ids'] = ['l999']
    write(paths['event_map'], mapping)
    for r in data['reviews'].values():
        if 'event_map' in r['inputs']: r['inputs']['event_map']['sha256'] = sha(paths['event_map'])
    write(state, data)
    with pytest.raises(HotspotReviewError, match='不存在'): gate.check(owner)


def test_final_coverage_gap_cannot_pass(packet):
    gate, owner, data, state, _ = packet
    data['reviews']['visual.final']['coverage']['ranges'] = [[0, 3], [5, 10]]
    write(state, data)
    with pytest.raises(HotspotReviewError, match='未覆盖区间'): gate.check(owner, 'delivery')


def test_cannot_bind_archive_script_as_current(packet):
    gate, owner, data, state, paths = packet
    old = owner / '_internal/old_script.md'
    old.write_bytes(paths['script_zh'].read_bytes())
    data['inputs']['script_zh'] = old.relative_to(gate.root).as_posix()
    for r in data['reviews'].values():
        if 'script_zh' in r['inputs']: r['inputs']['script_zh']['path'] = data['inputs']['script_zh']
    write(state, data)
    with pytest.raises(HotspotReviewError, match='归档'): gate.check(owner)


def test_final_review_never_inherits_design_pass(packet):
    gate, owner, data, state, _ = packet
    del data['reviews']['visual.final']
    write(state, data)
    gate.check(owner, 'pre_video')
    with pytest.raises(HotspotReviewError, match='visual.final'): gate.check(owner, 'delivery')


@pytest.mark.parametrize('kind', ['static_only', 'unverified'])
def test_final_motion_or_coverage_missing_blocks_delivery(packet, kind):
    gate, owner, data, state, _ = packet
    c = data['reviews']['visual.final']['coverage']
    if kind == 'static_only': c['motion_reviewed'] = False
    else: c['unverified'] = ['transitions']
    write(state, data)
    with pytest.raises(HotspotReviewError, match='尚未审完'): gate.check(owner, 'delivery')


def test_missing_hotspot_register_blocks_and_other_work_unchanged(packet, tmp_path):
    gate, owner, _, state, _ = packet
    state.unlink()
    with pytest.raises(HotspotReviewError, match='缺少'): gate.check(owner)
    gate.check(tmp_path / 'ai_videos/edu_videos/math/t01_linear')
    gate.check(tmp_path.parent / 'unrelated/gen.json')


def test_reviewer_register_cannot_overwrite_frozen_record(packet):
    gate, owner, data, _, _ = packet
    source = owner / 'reviews/content_record.json'
    write(source, data['reviews']['content.script'])
    with pytest.raises(HotspotReviewError, match='覆写'):
        gate.record(owner, 'content.script', source, '/root/content')


def test_no_voice_network_before_missing_review(packet, monkeypatch):
    from tools import media_audio
    gate, owner, _, state, _ = packet
    state.unlink()
    monkeypatch.setattr('tools.hotspot_review_gate.REPO', gate.root)
    monkeypatch.setattr(HotspotReviewGate, '__init__', lambda self: setattr(self, 'root', gate.root))
    monkeypatch.setattr(media_audio, 'MediaClient', lambda: pytest.fail('network before review'))
    with pytest.raises(HotspotReviewError): media_audio.run_manifest(owner / 'audio/gen.json', [])


def test_current_review_cannot_be_used_to_generate_old_narration(packet):
    gate, owner, _, _, _ = packet
    current = {'scenes': [{'shots': [{'lines': [{'text': 'fixture'}]}]}], 'say': {'fixture': 'spoken'}}
    for lang in ['zh', 'en']: write(owner / f'_internal/audio_manifest.{lang}.json', current)
    gate.check_speech(owner, {'items': [{'text': 'spoken'}]})
    with pytest.raises(HotspotReviewError, match='实际配音文字'):
        gate.check_speech(owner, {'items': [{'text': 'old generic story'}]})
    current['scenes'][0]['shots'][0]['lines'][0]['text'] = 'old generic story'
    write(owner / '_internal/audio_manifest.zh.json', current)
    with pytest.raises(HotspotReviewError, match='清单与当前'):
        gate.check_speech(owner, current)


def test_audio_revision_keeps_old_masters_and_rejects_path_escape(tmp_path):
    from tools.audio_preview import output_directory
    assert output_directory(tmp_path, 'zh', {}) == tmp_path / 'audio/preview'
    assert output_directory(tmp_path, 'en', {'audio_version': 'repair147'}) == tmp_path / 'audio/preview/repair147/en'
    with pytest.raises(ValueError, match='audio_version'):
        output_directory(tmp_path, 'zh', {'audio_version': '../../other'})


def test_remote_speech_can_partition_only_one_complete_current_line(packet):
    gate, owner, _, _, _ = packet
    current = {'scenes': [{'shots': [{'lines': [{'text': 'fixture'}]}]}]}
    for lang in ['zh', 'en']: write(owner / f'_internal/audio_manifest.{lang}.json', current)
    spec = {'items': [{'text': 'fix'}, {'text': 'ture'}],
            'speech_segments': [{'lang': 'zh', 'source_line': 'l01', 'segments': ['fix', 'ture']}]}
    gate.check_speech(owner, spec)


@pytest.mark.parametrize('parts,items,line', [
    (['fix'], ['fix'], 'l01'),
    (['ture', 'fix'], ['fix', 'ture'], 'l01'),
    (['fix', 'old'], ['fix', 'old'], 'l01'),
    (['fix', 'ture'], ['fix'], 'l01'),
    (['fix', 'ture'], ['fix', 'ture'], 'l999'),
])
def test_speech_partition_cannot_omit_reorder_or_insert_unapproved_text(packet, parts, items, line):
    gate, owner, _, _, _ = packet
    current = {'scenes': [{'shots': [{'lines': [{'text': 'fixture'}]}]}]}
    for lang in ['zh', 'en']: write(owner / f'_internal/audio_manifest.{lang}.json', current)
    with pytest.raises(HotspotReviewError, match='分句配音'):
        gate.check_speech(owner, {'items': [{'text': t} for t in items],
            'speech_segments': [{'lang': 'zh', 'source_line': line, 'segments': parts}]})


def collaborative_packet(packet):
    gate, owner, data, state, _ = packet
    series = owner.parents[2]
    write(series / 'hotspot_tracking.json', {'workflow': 'hotspot-tracking', 'require_module2_plan_confirmation': True})
    topic = owner.parent.parent / '02_topic' / owner.name
    final = topic / '03_handoff.md';final.parent.mkdir(parents=True);final.write_text('Detailed chosen plan', encoding='utf-8')
    ref = {'path': final.relative_to(gate.root).as_posix(), 'sha256': sha(final)}
    plan = {'status': 'confirmed', 'revision': 1, 'open_questions': [], 'final_plan': ref,
            'user_confirmation': {'quote': 'Use this detailed version', 'at': '2026-11-28T18:00:00+08:00', 'revision': 1, 'plan_sha256': sha(final)}}
    plan_path = topic / '_internal/creative_plan.json';write(plan_path, plan)
    data['inputs']['creative_plan'] = ref['path']
    for key, review in data['reviews'].items():
        if key.split('.')[0] in {'content', 'visual'}:review['inputs']['creative_plan'] = ref
    write(state, data)
    write(owner / 'production/state.json', {'module2_creative_plan': {'revision': 1, **ref}})
    return plan_path, plan, final


def test_confirmed_current_plan_is_required_before_audio_and_video(packet):
    gate, owner, _, _, _ = packet
    collaborative_packet(packet)
    for stage in ['pre_audio', 'pre_video', 'delivery']:gate.check(owner, stage)


@pytest.mark.parametrize('change', ['missing', 'discussion', 'direction_only', 'old_confirmation', 'open_question', 'changed_plan', 'old_m3_binding', 'missing_plan_review'])
def test_old_passes_cannot_cross_unconfirmed_or_changed_creative_plan(packet, change):
    gate, owner, data, state, _ = packet
    path, plan, final = collaborative_packet(packet)
    if change == 'missing':path.unlink()
    elif change == 'discussion':plan['status'] = 'discussion';write(path, plan)
    elif change == 'direction_only':plan['user_confirmation'] = None;write(path, plan)
    elif change == 'old_confirmation':plan['revision'] = 2;write(path, plan)
    elif change == 'open_question':plan['open_questions'] = ['Which content route?'];write(path, plan)
    elif change == 'changed_plan':final.write_text('Different creative plan', encoding='utf-8')
    elif change == 'old_m3_binding':write(owner / 'production/state.json', {'module2_creative_plan': {'revision': 0}})
    elif change == 'missing_plan_review':
        del data['reviews']['visual.design']['inputs']['creative_plan'];write(state, data)
    with pytest.raises(HotspotReviewError):gate.check(owner)
