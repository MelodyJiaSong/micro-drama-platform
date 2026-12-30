import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from tools.production_checklist import ProductionChecklist, ChecklistError, VideoSubmissionGate, VIDEO_TARGET


@pytest.fixture
def work(tmp_path):
    c = ProductionChecklist(tmp_path)
    owner = tmp_path / 'ai_videos/demo'
    owner.mkdir(parents=True)
    (owner / 'README.md').write_text('vision', encoding='utf-8')
    script = owner / 'script.md'
    script.write_text('story', encoding='utf-8')
    evidence = owner / 'reviews/pass.md'
    evidence.parent.mkdir()
    evidence.write_text('independent review', encoding='utf-8')
    c.initialize(owner)
    c.bind(owner, [str(script)])
    return c, owner, evidence


def finish(work):
    c, owner, evidence = work
    for item in c.spec['items']:
        c.complete(owner, item['id'], [str(evidence)], 'reviewer', 'verified current scope')


def test_pending_and_missing_refuse(work):
    c, owner, _ = work
    with pytest.raises(ChecklistError, match='未完成'):
        c.gate(owner / 'episodes/ep01/video.mp4')
    with pytest.raises(ChecklistError, match='缺少'):
        c.gate(c.root / 'ai_videos/missing')


def test_complete_current_evidence_allows_and_story_change_invalidates(work):
    c, owner, _ = work
    finish(work)
    c.gate(owner / 'renders/new.mp4')
    (owner / 'script.md').write_text('changed', encoding='utf-8')
    with pytest.raises(ChecklistError, match='已变'):
        c.gate(owner)


def test_manual_ticks_do_not_override_schema_validation(work):
    c, owner, evidence = work
    path = owner / 'preview.json'
    path.write_text('{"seedance":{"groups":[], "validation":"passed"}}', encoding='utf8')
    c.bind(owner, [str(path)])
    finish(work)
    page = (owner / 'production_checklist.md').read_text('utf8')
    assert 'Prompt Schema | 未通过' in page
    assert '上传参考 Schema | 未通过' in page
    with pytest.raises(ChecklistError, match='必验失败'):
        c.gate(path)


def test_new_episode_or_changed_evidence_invalidates(work):
    c, owner, evidence = work
    finish(work)
    evidence.write_text('changed report', encoding='utf-8')
    with pytest.raises(ChecklistError, match='证据已变'):
        c.gate(owner)
    finish(work)
    (owner / 'new_story.md').write_text('new episode', encoding='utf-8')
    with pytest.raises(ChecklistError, match='资料已变'):
        c.gate(owner)


def test_revoked_audience_review_blocks_already_completed_checklist(work, monkeypatch):
    from tools.hotspot_review_gate import HotspotReviewGate, HotspotReviewError
    c, owner, _ = work
    finish(work)
    # Revoking a JSON review or enabling phone review need not alter the bound
    # story. Previously nine completed items could still admit a new render.
    monkeypatch.setattr(HotspotReviewGate, 'check', Mock(
        side_effect=HotspotReviewError('visual.design手机审查未完成')))
    with pytest.raises(ChecklistError, match='手机审查未完成'):
        c.gate(owner / 'renders/new.mp4')


def test_checkbox_forgery_and_copy_do_not_allow(work):
    c, owner, _ = work
    (owner / 'production_checklist.md').write_text('[x] everything', encoding='utf-8')
    with pytest.raises(ChecklistError): c.gate(owner)
    state = json.loads((owner / 'production_checklist.json').read_text(encoding='utf-8'))
    for item in state['items'].values(): item['status'] = 'complete'
    (owner / 'production_checklist.json').write_text(json.dumps(state), encoding='utf-8')
    with pytest.raises(ChecklistError, match='完成项缺少'): c.gate(owner)


def test_hold_and_educational_topic_do_not_inherit_series_pass(work):
    c, owner, _ = work
    finish(work)
    (owner / 'production_hold.json').write_text('{"active":true}', encoding='utf-8')
    with pytest.raises(ChecklistError, match='暂停'): c.gate(owner)
    topic = c.root / 'ai_videos/edu_videos/tansuo/t01_chip'
    assert c.owner(topic / 'renders/a.mp4') == topic
    with pytest.raises(ChecklistError): c.gate(topic)


def test_dated_hotspot_production_has_own_gate_and_is_discovered(tmp_path):
    c = ProductionChecklist(tmp_path)
    series = tmp_path / 'ai_videos/edu_videos/demo'
    topic = series / '2026-11-28/03_production/t04_car_ai'
    topic.mkdir(parents=True)
    (series / 'README.md').write_text('series', encoding='utf-8')
    assert c.owner(topic / 'renders/a.mp4') == topic
    assert topic in c.owners()
    assert c.owner(series / 't03_legacy/renders/a.mp4') == series / 't03_legacy'
    with pytest.raises(ChecklistError, match='缺少'):
        c.gate(topic)


@pytest.mark.parametrize('module', ['02_topic', '03_production'])
def test_dated_hotspot_request_log_stays_with_selected_topic(tmp_path, module):
    from tools.service_request import RequestLog
    topic = tmp_path / 'ai_videos/edu_videos/demo/2026-11-28' / module / 't04_car_ai'
    assert RequestLog.resolve(topic / 'audio/preview/file.wav') == topic / '_internal' / 'request_log.md'


@pytest.mark.parametrize('module,operation,args,kwargs', [
    ('transport', 'dreamina', ('multimodal2video', '--prompt', 'x'), {}),
    ('creation', 'generate', ('video',), {'target':'ai_videos/demo'}),
    ('jimeng_api', 'submit', ('action', {}), {'target':'ai_videos/demo'}),
    ('creation', 'cli', ('generate', '--kind=video', '--out=ai_videos/demo/a.json'), {}),
])
def test_all_video_adapters_gate_before_network(monkeypatch, module, operation, args, kwargs):
    from tools.media_client import MediaClient
    check = Mock(side_effect=ChecklistError('blocked'))
    monkeypatch.setattr(VideoSubmissionGate, 'require', check)
    client = MediaClient(token='test')
    client.request = Mock(side_effect=AssertionError('network must not run'))
    with pytest.raises(ChecklistError): client.provider(module, operation, args, kwargs)
    client.request.assert_not_called()


def test_queries_and_audio_not_blocked(monkeypatch):
    check = Mock(side_effect=AssertionError('must not check'))
    monkeypatch.setattr(VideoSubmissionGate, 'require', check)
    VideoSubmissionGate.provider('transport','dreamina',('query_result','--submit_id','id'),{})
    VideoSubmissionGate.provider('transport','download',('dreamina','url'),{})
    VideoSubmissionGate.provider('creation','generate',('voice',),{})
    assert not VideoSubmissionGate.video_model('eleven_v4')
    assert not VideoSubmissionGate.video_model('suno')
    assert not VideoSubmissionGate.video_model('orchestra_score')
    assert VideoSubmissionGate.video_model('orchestra_score_video')
    assert VideoSubmissionGate.video_model('unknown_score')
    check.assert_not_called()


def test_request_log_blocks_and_restores_context(tmp_path, monkeypatch):
    from tools.service_request import RequestLog
    monkeypatch.setattr(VideoSubmissionGate, 'require', Mock(side_effect=ChecklistError('blocked')))
    call = Mock()
    with pytest.raises(ChecklistError):
        RequestLog(tmp_path / 'ai_videos/demo/video.mp4').invoke('dreamina','multimodal2video',{},call)
    call.assert_not_called()
    assert VIDEO_TARGET.get() is None


def test_unified_video_job_without_target_blocks(monkeypatch):
    from tools.media_client import MediaClient, HttpClient
    monkeypatch.setattr(HttpClient, 'request', Mock(side_effect=AssertionError('network')))
    with pytest.raises(ChecklistError, match='归属'):
        MediaClient(token='test').generate('seedance2.5','x',authorization='test')


def test_raw_provider_request_cannot_bypass_gate(monkeypatch):
    from tools.media_client import MediaClient, HttpClient
    monkeypatch.setattr(HttpClient, 'request', Mock(side_effect=AssertionError('network')))
    with pytest.raises(ChecklistError, match='归属'):
        MediaClient(token='test').request('POST','/v1/provider/transport/dreamina',json={
            'args':['text2video','--prompt','test'],'kwargs':{}})


def test_completed_read_view_fits_one_page(work):
    _, owner, _ = work
    page = (owner / 'production_checklist.md').read_text(encoding='utf-8')
    assert len(page.splitlines()) <= 22
    assert page.count('| ☐ |') == 9
