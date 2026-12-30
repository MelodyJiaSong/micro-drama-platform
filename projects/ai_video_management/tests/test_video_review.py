"""All browser writes use a temporary review and a fake media connection."""
import json
import re
from unittest.mock import Mock
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from apps.api.routes import video_review__route as route
from tools import video_review as review
from tools.scene_review import Episode
from tools.production_checklist import ChecklistError, VideoSubmissionGate
from tools.reference_use import policy_for
from tools.visual_usage import PREVIEW, REFERENCE

ORIGIN = 'http://127.0.0.1:8766'
HEADERS = {'Origin': ORIGIN, 'Sec-Fetch-User': '?1', 'Sec-Fetch-Mode': 'navigate',
           'Sec-Fetch-Site': 'same-origin', 'Sec-Fetch-Dest': 'document'}


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    monkeypatch.setattr(review, 'QUEUE', tmp_path / '.audit')
    monkeypatch.setattr(review, 'ROOT', tmp_path)
    owner = tmp_path / 'ai_videos/demo'
    source = owner / 'episodes/ep01/audio_preview.json'
    source.parent.mkdir(parents=True)
    (owner / review.STATE).write_text('{}')
    checklist = route.ProductionChecklist(tmp_path)
    monkeypatch.setattr(checklist, 'gate', Mock())
    monkeypatch.setattr(route, 'ProductionChecklist', lambda: checklist)
    monkeypatch.setattr(review, 'ProductionChecklist', lambda: checklist)
    # Isolate the HTTP approval protocol. The schema and scene gates have independent tests.
    from tools import asset_registry, seedance_schema
    monkeypatch.setattr(review.preview_handoff, 'check', Mock())
    monkeypatch.setattr(review, 'require_scene_review', Mock())
    monkeypatch.setattr(asset_registry, 'check_pointers', Mock(return_value=True))
    monkeypatch.setattr(seedance_schema, 'require_compiled', Mock())
    Image.new('RGB', (8, 6), 'brown').save(tmp_path / 'ref.jpg')
    sha = checklist.sha(tmp_path / 'ref.jpg')
    policy = policy_for(source.parent)
    policy.parent.mkdir()
    policy.write_text(json.dumps(dict(review={}, allowed={sha: ['layout']})), encoding='utf8')
    data = {'items': [], 'seedance': {'model': 'Seedance 2.5', 'format': '16:9 · 720p', 'groups': []}}
    data['seedance']['visualUsage'] = {'ref.jpg': dict(kind='image', sha256=sha, referenceUse=REFERENCE, purpose='layout')}
    for n in range(1, 5):
        gid = f'B0{n}'
        shots = []
        for j in range(2 if n == 2 else 1):
            data['items'].append(dict(title=f'镜头{n}-{j}', t=0, end=1))
            shots.append(dict(item=len(data['items']), text=f'{gid}<script>', staging=dict(key=f'{n}-{j}', view='@图片1')))
        data['seedance']['groups'].append(dict(id=gid, seconds=4, prefix='a', suffix='b', shots=shots,
            inputs=[dict(tag='@图片1', name='位置图', kind='image', path='ref.jpg', role='位置', sha256=sha,
                         referenceUse=REFERENCE, purpose='layout')]))
    source.write_text(json.dumps(data), encoding='utf8')
    plan = review.snapshot(source, {'B02': '位置错误', 'B04': '反打'})
    monkeypatch.setattr(review, 'example_plan', lambda: plan)
    batch = review.save(plan)
    app = FastAPI()
    app.include_router(route.router)
    client = TestClient(app, base_url=ORIGIN)
    fake = Mock(url='http://127.0.0.1:8771')
    fake.upload.return_value = dict(id='test', sha256=sha)
    monkeypatch.setattr(route, 'MediaClient', lambda: fake)
    return client, fake, '/video-review/' + batch, source


def test_trial_counts_one_shot_and_lists_only_supplied_uploads(scenario):
    c, fake, _, source = scenario
    data = json.loads(source.read_bytes())
    group = data['seedance']['groups'][0]
    remote = dict(group, id='remote')
    group['shots'] = [dict(group['shots'][0], staging=dict(key='1-0', view='本地机位'))]
    group['inputs'] = [dict(group['inputs'][0], name='水面', path='water.png', purpose='plate')]
    Image.new('RGB', (8, 6), 'blue').save(review.ROOT / 'water.png')
    sha = route.ProductionChecklist().sha(review.ROOT / 'water.png')
    group['inputs'][0]['sha256'] = sha
    data['seedance']['visualUsage']['water.png'] = dict(kind='image', sha256=sha, referenceUse=REFERENCE, purpose='plate')
    policy = policy_for(source.parent)
    registry = json.loads(policy.read_bytes())
    registry['allowed'][sha] = ['plate']
    policy.write_text(json.dumps(registry), encoding='utf8')
    group['alternatives'] = [remote, dict(group, id='local2')]
    source.write_text(json.dumps(data), encoding='utf8')
    plan = review.snapshot(source, {'B01': '原图', 'remote': '加位置图', 'local2': '实景'})
    html = c.get('/video-review/' + review.save(plan)).text
    assert '1 镜 · 3 条视频' in html and '约 240 积分' in html
    assert html.count('位置图仅供本地校准，不上传') == 2
    assert html.count('alt="机位位置图"') == 1 and html.count('path=water.png') == 2
    fake.upload.assert_not_called()


def test_only_human_navigation_for_frozen_subset(scenario):
    c, fake, url, source = scenario
    demo = c.get('/video-review/example').text
    assert 'disabled' in demo and '<form' not in demo
    html = c.get(url).text
    assert '3 镜 · 2 条视频' in html and '镜头2-1' in html and '镜头1-0' not in html
    assert '<script>' not in html and 'B02&lt;script&gt;' in html
    data = dict(confirm=re.search('name="confirm"\\s+value="([^"]+)"', html)[1])
    assert c.post(url, data=data).status_code == 403
    assert c.post(url, data={**data, 'more': 'B01'}, headers=HEADERS).status_code == 403
    assert c.post(url, data=dict(confirm='bad'), headers=HEADERS).status_code == 403
    fake.upload.assert_not_called()
    jobs = []

    def submit(method, path, json):
        assert path == '/v1/reviewed-video' and set(json) == {'ticket'}
        assert (source.parents[0] / '_internal/request_log.md').exists()
        def claim():
            return c.post('/api/video-review/claim', content=json['ticket'])
        jobs.append(claim().json())
        assert claim().status_code == 403
        return {'submit_id': 'mock'}
    fake.request.side_effect = submit
    for _ in range(2):
        result = c.post(url, data=data, headers=HEADERS)
        assert result.status_code == 200 and '<form' not in result.text
    assert len(jobs) == 2
    assert [j['prompt'].splitlines()[1][:3] for j in jobs] == ['B02', 'B04']


def test_waiting_receipt_refresh_is_read_only(scenario, monkeypatch):
    c, fake, url, _ = scenario
    batch = url.split('/')[-1]
    review.reserve(batch, review.fingerprint(review.load(batch)))
    result = c.get(url)
    assert result.headers['Refresh'] == '15'
    assert '已提交 0/2 条' in result.text and '<form' not in result.text
    fake.request.assert_not_called()
    fake.upload.assert_not_called()


def test_stale_and_unknown_stop(scenario):
    c, fake, url, source = scenario
    data = dict(confirm=re.search('name="confirm"\\s+value="([^"]+)"', c.get(url).text)[1])
    raw = source.read_bytes()
    source.write_bytes(raw + b' ')
    assert c.post(url, data=data, headers=HEADERS).status_code == 409
    fake.upload.assert_not_called()
    source.write_bytes(raw)
    fake.request.side_effect = TimeoutError('unknown')
    stopped = c.post(url, data=data, headers=HEADERS)
    assert '已停止' in stopped.text and '已提交 0/2 条' in stopped.text
    assert 'Refresh' not in stopped.headers
    c.post(url, data=data, headers=HEADERS)
    fake.request.assert_called_once()


def test_replacing_scope_invalidates_old_tab(scenario):
    c, fake, url, source = scenario
    data = dict(confirm=re.search(r'name="confirm"\s+value="([^"]+)"', c.get(url).text)[1])
    review.save(review.snapshot(source, {'B01': '新范围'}))
    assert c.get(url).status_code == 409
    assert c.post(url, data=data, headers=HEADERS).status_code == 409
    fake.upload.assert_not_called()


def test_completed_checklist_not_enough(monkeypatch):
    monkeypatch.setattr(route.ProductionChecklist, 'gate', Mock())
    with pytest.raises(ChecklistError, match='本人'):
        VideoSubmissionGate.require('ai_videos/demo')
    for kind in ('voice', 'music', 'image', 'voice_direction'):
        VideoSubmissionGate.provider('creation', 'generate', (kind,), {})
    VideoSubmissionGate.provider('transport', 'dreamina', ('query_result',), {})


def test_new_drama_batch_requires_registration_and_shows_separate_files(scenario):
    client, fake, _, source = scenario
    data = json.loads(source.read_bytes())
    usage = data['seedance'].pop('visualUsage')
    source.write_text(json.dumps(data))
    with pytest.raises(ValueError, match='visualUsage'):
        review.snapshot(source, {'B01': '新批次'})
    data['seedance']['visualUsage'] = usage
    (review.ROOT / 'local.png').write_bytes(b'view')
    sha = route.ProductionChecklist().sha(review.ROOT / 'local.png')
    data['items'][0].update(image='local.png', referenceUse=PREVIEW)
    usage['local.png'] = dict(kind='image', sha256=sha, referenceUse=PREVIEW, purpose='board')
    source.write_text(json.dumps(data))
    registry = policy_for(source.parent)
    policy = json.loads(registry.read_bytes())
    policy['review'][sha] = 'local.png'
    registry.write_text(json.dumps(policy))
    plan = review.snapshot(source, {'B01': '分开核对'})
    assert [r['path'] for r in plan['rows'][0]['inputs']] == ['ref.jpg']
    html = client.get('/video-review/' + review.save(plan)).text
    assert '生成参考 · 发给模型（1 份）' in html and '空间位置' in html
    assert '仅预览 · 不上传（1 份）' in html and '分镜审看' in html
    assert html.index('生成参考 · 发给模型') < html.index('仅预览 · 不上传') < html.index('local.png')
    fake.upload.assert_not_called()


def test_legacy_pending_cannot_confirm_and_receipts_are_readable(scenario):
    client, fake, url, _ = scenario
    plan = review.load(url.split('/')[-1])['plan']
    del plan['visualUsageVersion']
    batch = review.save(plan)
    old = '/video-review/' + batch
    html = client.get(old).text
    assert '旧清单仅供查看' in html and '<form' not in html
    for resume in (False, True):
        with pytest.raises(ValueError, match='旧清单'):
            review.reserve(batch, review.fingerprint(review.load(batch)), resume=resume)
    (review.QUEUE / batch / 'clicked.json').write_text('{}')
    receipt = client.get(old)
    assert receipt.status_code == 200 and '查看' not in receipt.text.split('<footer>')[-1]
    assert '刷新回执' in receipt.text and '已提交 0/2 条' in receipt.text
    fake.upload.assert_not_called()


@pytest.mark.parametrize('fault', ['removed', 'preview', 'replaced', 'missing'])
def test_new_approval_rechecked_before_any_upload(scenario, fault):
    client, fake, url, source = scenario
    token = re.search(r'name="confirm"\s+value="([^"]+)"', client.get(url).text)[1]
    registry = policy_for(source.parent)
    policy = json.loads(registry.read_bytes())
    if fault == 'removed':
        policy['allowed'].clear()
    elif fault == 'preview':
        policy['review'][next(iter(policy['allowed']))] = 'local.png'
    elif fault == 'replaced':
        (review.ROOT / 'ref.jpg').write_bytes(b'changed')
    registry.write_text(json.dumps(policy))
    if fault == 'missing':
        registry.unlink()
    assert client.post(url, data=dict(confirm=token), headers=HEADERS).status_code == 409
    assert not (review.QUEUE / url.split('/')[-1] / 'clicked.json').exists()
    fake.upload.assert_not_called()
    fake.request.assert_not_called()


@pytest.mark.parametrize('fault', ['later_file', 'revoked', 'wrong_use'])
def test_background_job_rechecks_later_rows_before_first_upload(scenario, fault):
    _, fake, url, source = scenario
    data = json.loads(source.read_bytes())
    ref = data['seedance']['groups'][3]['inputs'][0]
    new = review.ROOT / 'second.jpg'
    new.write_bytes((review.ROOT / 'ref.jpg').read_bytes())
    ref['path'] = new.name
    usage = data['seedance']['visualUsage']
    usage[new.name] = usage['ref.jpg']
    source.write_text(json.dumps(data))
    batch = review.save(review.snapshot(source, {'B02': '先', 'B04': '后'}))
    plan = review.reserve(batch, review.fingerprint(review.load(batch)))
    if fault == 'later_file':
        new.write_bytes(b'changed between confirmation and upload')
    elif fault == 'revoked':
        policy_for(source.parent).write_text('{"allowed": {}, "review": {}}')
    else:
        plan['rows'][-1]['inputs'][0]['referenceUse'] = PREVIEW
    route._dispatch(batch, plan)
    assert 'stopped' in json.loads((review.QUEUE / batch / '0.json').read_bytes())
    assert not (review.QUEUE / batch / '1.json').exists()
    fake.upload.assert_not_called()
    fake.request.assert_not_called()


def test_educational_source_does_not_require_drama_approval(scenario):
    _, fake, _, source = scenario
    data = json.loads(source.read_bytes())
    del data['seedance']['visualUsage']
    edu = review.ROOT / 'ai_videos/edu_videos/demo/t01_topic'
    edu.mkdir(parents=True)
    (edu / review.STATE).write_bytes(b'{}')
    target = edu / 'preview.json'
    target.write_text(json.dumps(data))
    plan = review.snapshot(target, {'B02': '教学'})
    assert not review.needs_usage(plan) and 'visualUsageVersion' not in plan
    fake.upload.assert_not_called()


def setup_scene(source):
    from tools.scene_review import Scene, sha
    data = json.loads(source.read_text(encoding='utf8'))
    for j, shot in enumerate(data['seedance']['groups'][1]['shots'], 1):
        shot['staging']['key'] = f's3_st{j}'
    source.write_text(json.dumps(data), encoding='utf8')
    s = Scene('demo', 'ep01', 's3')
    preview = s.episode / 'previews' / 'first'
    preview.mkdir(parents=True)
    movie = preview / 'video.mp4'
    movie.write_bytes(b'test')
    items = [dict(shot=f's3_st{n}', t=n, end=n+1, title=f'S3 st{n}') for n in (1, 2)]
    (preview/'preview.json').write_text(json.dumps(dict(items=items,sha256=sha(movie),
         video=movie.relative_to(review.ROOT).as_posix())),encoding='utf8')
    board = preview.parent / 'board'
    board.mkdir()
    audio = board / 'story.wav'
    audio.write_bytes(b'test audio')
    (board/'audio_preview.json').write_text(json.dumps(dict(
        audio=audio.relative_to(review.ROOT).as_posix(), items=[dict(chapter='s3'),dict(chapter='s4')]
    )), encoding='utf8')
    analysis = dict(cause='动作脱节',precheck='可提前检查',miss='未核对分镜',prevention='连看前后分镜',decision='不新增',
                    rationale='原测试只检查画面 <script>',evidence='选片记录')
    issues = [dict(id=f'i{n}', shots=[f's3_st{n}'], problem='bad <script>', solution='补拍', missing='无旧片',analysis=analysis,
                   origin='review', state='pending', groups=['B02']) for n in (1, 2)]
    s.append(dict(title='第一轮',storyboard='board',before='first',issues=issues))
    return Scene(*s.key), issues


def test_unregistered_scene_input_files_cannot_be_used_as_an_alternative_plan(scenario):
    from tools.scene_review import sha
    client, fake, _, source = scenario
    scene, issues = setup_scene(source)
    draft = scene.episode / 'previews/first/preview.json'
    data = json.loads(draft.read_bytes())
    scene.append(dict(title='对照', storyboard='board', before='first', issues=issues))
    group = json.loads(source.read_bytes())['seedance']['groups'][1]
    for n, (item, shot) in enumerate(zip(data['items'], group['shots']), 1):
        item.update(chapter='s3', shot=f'st{n}')
        shot['item'] = n
    prompt = draft.parent / 'prompt.txt'
    prompt.write_bytes(b'a\nB02<script>\nB02<script>\nb')
    rel = lambda path: path.relative_to(review.ROOT).as_posix()
    group.update(promptPath=rel(prompt), promptSha256=sha(prompt), inputs=[])
    upload = draft.parent / 'upload'
    upload.mkdir()
    for kind in ['image', 'video', 'audio']:
        path = upload / kind
        path.write_bytes(kind.encode())
        group['inputs'].append(dict(tag=kind, role=kind, name=kind, path=rel(path), kind=kind, sha256=sha(path)))
    data['seedance'] = dict(cutSha256=data['sha256'], model='Seedance', format='720p', groups=[group])
    draft.write_text(json.dumps(data), encoding='utf8')
    (scene.folder / 'shot_inputs.json').write_text(json.dumps(dict(source=rel(draft), sha256=sha(draft))))
    html = client.get(scene.url).text
    assert 'class="shot-inputs"' not in html
    assert '本集未登记逐场选包' in html
    endpoint = '/api/seedance-inputs'
    assert client.get(endpoint).json()['scenes'] == []
    assert client.get(endpoint + '?index_only=true').json() == {'scenes': []}
    assert client.get(endpoint, params={'scene': '/'.join(scene.key)}).status_code == 404
    assert client.get(endpoint, params={'scene': '../s3'}).status_code == 404
    fake.generate.assert_not_called()


def test_scene_review_and_input_list_use_single_registered_key(scenario, monkeypatch):
    from types import SimpleNamespace
    from tools import seedance_audit, scene_assets
    client, fake, _, source = scenario
    scene, issues = setup_scene(source)
    scene.append(dict(title='对照', storyboard='board', before='first', issues=issues))
    drama, episode, sid = scene.key
    key = episode + "_" + sid
    name = "/".join([drama, episode, key])
    (scene.episode / scene_assets.FILE).write_text("{}")
    def load(ep):
        if ep != scene.episode:
            raise ValueError("unreadable episode")
        return SimpleNamespace(scenes={key:SimpleNamespace(part=episode,title='室内')})
    other = scene.episode.parent / "ep99" / scene_assets.FILE
    other.parent.mkdir(parents=True)
    other.write_text("{}")
    monkeypatch.setattr(scene_assets, "load", load)
    monkeypatch.setattr(seedance_audit, "audit_scene", lambda root, ep, k: {"checked":k})
    endpoint = "/api/seedance-inputs"
    assert client.get(endpoint + "?index_only=true").json() == {"scenes":[name]}
    assert client.get(endpoint, params={"scene":name}).json()["checked"] == key
    assert client.get(endpoint, params={"scene":"/".join(scene.key)}).status_code == 404
    broken = client.get(endpoint, params={"scene":f"{drama}/ep99/ep99_s1"}).json()
    assert broken["error"] and all(c["status"]=="failed" for c in broken["validation"])
    assert 'scene='+name.replace("/", "%2F") in client.get(scene.url).text
    fake.generate.assert_not_called()


def test_scene_two_rounds_and_stale_click(scenario):
    from tools.scene_review import Scene
    client, fake, _, source = scenario
    s, issues = setup_scene(source)
    ep = Episode(*s.key[:2])
    assert '<form' not in client.get(s.url).text
    assert '待备齐' in client.get(ep.url).text
    batch = ep.prepare(str(source))
    assert ep.prepare(str(source)) == batch
    html = client.get(ep.url).text
    assert html.count('<form') == 1 and html.count('class="case"') == 2
    assert 'bad &lt;script&gt;' in html and '2 镜 · 1 条视频' in html
    data = dict(confirm=re.search('name="confirm"\\s+value="([^"]+)"',html)[1])
    url = '/video-review/'+batch
    assert client.post(url,data=data).status_code == 403
    issues[0].update(state='edited',solution='改用反应镜头')
    s.append(dict(title='新剪辑',before='first',after='first',issues=issues[:1]))
    html = client.get(ep.url).text
    assert html.index('第 02 轮') < html.index('第 01 轮')
    assert '1 个需重出' in html and '后续有更新' in html and '<form' not in html
    assert client.get(url).status_code == 409
    assert client.post(url,data=data, headers=HEADERS).status_code == 409
    with pytest.raises(ValueError,match='镜头'):
        Episode(*s.key[:2]).prepare(str(source))
    fake.upload.assert_not_called()


def test_another_part_diagnosis_cannot_enter_existing_episode_queue(scenario):
    from tools.scene_review import Scene
    client, fake, _, source = scenario
    scene, issues = setup_scene(source)
    ep = Episode(*scene.key[:2])
    first = scene.episode / 'previews/first/preview.json'
    cut = json.loads(first.read_bytes())
    cut.update(part='ep03', items=[dict(shot='s4_st1', t=1, end=2, title='新场')])
    first.write_text(json.dumps(cut))
    other = Scene(*scene.key[:2], 's4')
    other.append(dict(title='只记录', before='first', storyboard='board', issues=[
        dict(issues[0], shots=['s4_st1'], state='noted')]))
    after = Episode(*scene.key[:2])
    assert after.binding == ep.binding and after.reasons() == ep.reasons()
    page = client.get(other.url).text
    assert 'EP03 · S4' in page and '已记录 · 未列入重出' in page
    assert '<form' not in page and '整集出片清单' not in page
    assert other.url in client.get(ep.url).text
    fake.upload.assert_not_called()


def test_copy_keys_survive_new_round_and_same_shot(scenario):
    from tools.scene_review import Scene, lookup
    client, fake, _, source = scenario
    s, issues = setup_scene(source)
    key = s.codes['i1']
    assert key != s.codes['i2']
    assert lookup(key)['id'] == 'i1'
    s.append(dict(title='另一轮',before='first',issues=[
        dict(issues[0],id='new'),dict(issues[0],problem='重新核对')]))
    updated = Scene(*s.key)
    assert updated.codes['i1'] == key and len(set(updated.codes.values())) == 3
    assert lookup(key)['history'][-1]['problem'] == '重新核对'
    with pytest.raises(ValueError):
        lookup('D_demo-EP01-S3-99')
    for url in (s.url,Episode(*s.key[:2]).url):
        response = client.get(url)
        assert response.text.count(f'<code>{key}</code>') == 2
        assert response.text.count(f'id="{key}"') == 1
        assert 'type="button" class="copy-key"' in response.text
        assert "script-src 'sha256-" in response.headers['Content-Security-Policy']
    assert 'script-src' not in client.get('/video-review').headers['Content-Security-Policy']
    fake.request.assert_not_called()


def test_issue_analysis_is_required_and_visible(scenario):
    from tools.scene_review import lookup
    client, fake, _, source = scenario
    scene, issues = setup_scene(source)
    for field in issues[0]['analysis']:
        incomplete = dict(issues[0],analysis={**issues[0]['analysis'],field:' '})
        with pytest.raises(ValueError,match='四项复盘'):
            scene.append(dict(title='不完整',before='first',issues=[incomplete]))
    for url in (scene.url, Episode(*scene.key[:2]).url):
        html = client.get(url).text
        assert html.count('四项复盘') == 2 and html.count('核对依据') == 2
        assert html.count('原测试只检查画面 &lt;script&gt;') == 2
    assert lookup(scene.codes['i1'])['history'][0]['analysis']==issues[0]['analysis']
    fake.request.assert_not_called()


def test_review_links_and_preflight_persist_per_round(scenario):
    from tools.scene_review import Scene
    client, fake, _, source = scenario
    s, issues = setup_scene(source)
    s.append(dict(title='第二轮',before='first',issues=issues))
    for url in (s.url, Episode(*s.key[:2]).url):
        html = client.get(url).text
        assert html.count('有声预览 ↗') == html.count('成片 · 试剪 ↗') == 3
        assert 'board&amp;audio=1&amp;scene=s3&amp;v=' in html
        assert 'first&amp;scene=s3&amp;v=' in html
        assert '生成视频前能发现什么' in html and '可提前检查' in html
    (s.episode/'previews/board/story.wav').write_bytes(b'changed')
    with pytest.raises(ValueError, match='原故事板音频已改变'):
        Scene(*s.key).append(dict(title='第三轮',before='first',issues=issues))
    fake.request.assert_not_called()


def test_scene_one_click_for_shared_group(scenario):
    client, fake, _, source = scenario
    s, issues = setup_scene(source)
    ep = Episode(*s.key[:2])
    assert '<form' not in client.get(ep.url).text
    batch = ep.prepare(str(source))
    html = client.get(ep.url).text
    data = dict(confirm=re.search('name="confirm"\\s+value="([^"]+)"',html)[1])
    fake.request.assert_not_called()
    fake.request.return_value = dict(submit_id='mock')
    for _ in range(2):
        client.post('/video-review/'+batch, data=data, headers=HEADERS)
    fake.request.assert_called_once()
    assert '<form' not in client.get(ep.url).text and '已提交 · mock' in client.get(ep.url).text
    with pytest.raises(ValueError,match='同一页'):
        s.append(dict(title='跨场',before='first',issues=[dict(issues[0],shots=['s2_st1'])]))
    assert client.get('/video-review/scenes/demo/ep01/s7').status_code == 404



def test_episode_single_click_all_scenes_and_unchanged_history(scenario):
    from tools.scene_review import Scene
    client, fake, _, source = scenario
    s, issues = setup_scene(source)
    data = json.loads(source.read_text(encoding='utf8'))
    data['seedance']['groups'][0]['shots'][0]['staging']['key'] = 's4_st1'
    source.write_text(json.dumps(data),encoding='utf8')
    preview = s.episode/'previews/first/preview.json'
    cut = json.loads(preview.read_text(encoding='utf8'))
    cut['items'].append(dict(shot='s4_st1',t=4,end=6,title='蓝巾'))
    preview.write_text(json.dumps(cut),encoding='utf8')
    first = (s.folder/'0001.json').read_bytes()
    ep = Episode(*s.key[:2])
    obsolete = ep.prepare(str(source))
    stale = client.get(ep.url).text
    token = re.search('name="confirm"\\s+value="([^"]+)"', stale)[1]
    second = Scene('demo','ep01','s4')
    second.append(dict(title='另一个场',before='first',storyboard='board',issues=[
        dict(issues[0],shots=['s4_st1'],groups=['B01'])]))
    assert '<form' not in client.get(ep.url).text
    assert client.post('/video-review/'+obsolete,data=dict(confirm=token),headers=HEADERS).status_code == 409
    fake.upload.assert_not_called()
    batch = Episode(*ep.key).prepare(str(source))
    for scene in (s,second):
        page = client.get(scene.url).text
        assert '<form' not in page and 'id="queue"' not in page and ep.url+'#queue' in page
        assert 'class="problem"' in page and 'class="solution"' in page
    html = client.get(ep.url).text
    assert ep.url in client.get('/video-review').text
    assert html.count('<form') == 1 and html.count('id="queue"') == 1
    assert html.count('class="case"') == 3 and '确认出片 · 3 镜 · 2 条视频' in html
    assert html.index('id="s3"') < html.index('id="s4"') < html.index('id="queue"')
    url = '/video-review/'+batch
    redirect = client.get(url,follow_redirects=False)
    assert redirect.headers['location'] == ep.url+'#queue'
    token = re.search('name="confirm"\\s+value="([^"]+)"',html)[1]
    fake.request.return_value = dict(submit_id='mock')
    for _ in range(2):
        client.post(url,data=dict(confirm=token),headers=HEADERS)
    assert fake.request.call_count == 2
    assert not Episode(*ep.key).pending
    s.append(dict(title='再次看片',before='first',issues=[dict(issues[0],state='closed')]))
    assert (s.folder/'0001.json').read_bytes() == first
    after = client.get(ep.url).text
    assert '<form' not in after and '已提交 · mock' in after
    assert not Episode(*ep.key).pending



def _turns(url, instruction, *after):
    def turn(role,text):
        return dict(time='2100-01-01T00:00:00+00:00',role=role,text=text,id='event',
                    session_id='codex:main',redacted=False,truncated=False)
    return [turn('assistant',ORIGIN+url),turn('user',instruction),*(turn('user',x) for x in after)]


@pytest.mark.parametrize('text', ['好的','确认','可以','先别出片','要出片吗？','你必须明确说出片','“出片”',
                                  '如果通过就出片','只出片第一条','把流程改成明确说出片','出片后先等等'])
def test_explicit_only(text,scenario):
    from tools.video_chat import find_approval
    _, fake,url,_=scenario
    batch=url.split('/')[-1]
    with pytest.raises(ValueError):
        find_approval(batch,review.load(batch),_turns(url,text))
    fake.request.assert_not_called()


def test_chat_scope_and_cancellation(scenario):
    from tools.video_chat import find_approval
    _, fake,url,_=scenario
    batch=url.split('/')[-1]
    record=review.load(batch)
    assert find_approval(batch,record,_turns(url,'好的，出片吧'))['channel']=='chat'
    for turns in (_turns(url,'出片','取消'),_turns(url,'出片','换镜头'),_turns(url,'出片')[1:],
                  _turns('/video-review/'+'a'*32,'出片'),_turns(url,'出片','点击了，没效果','暂停')):
        with pytest.raises(ValueError):
            find_approval(batch,record,turns)
    fake.request.assert_not_called()


def test_chat_requires_the_current_unambiguous_list(scenario):
    from tools.video_chat import find_approval
    _, fake, url, _ = scenario
    batch = url.split('/')[-1]
    record = review.load(batch)
    for text in ('出片', '请直接出片', '按这批，出片吧！', '好的，重新出片吧'):
        proof = find_approval(batch, record, _turns(url, text))
        assert proof['batch'] == batch and proof['digest'] == review.fingerprint(record)
    for turns in (
        _turns(url, '出片了'),
        _turns(url, '出片', '点击了，没效果'),
        _turns(url + ' ' + ORIGIN + '/video-review/' + 'f'*32, '出片'),
        _turns(url, '出片', '先把第一条换掉'),
        _turns(url, '出片', '撤回'),
    ):
        with pytest.raises(ValueError):
            find_approval(batch, record, turns)
    for field in ('redacted', 'truncated'):
        turns = _turns(url, '出片')
        turns[-1][field] = True
        with pytest.raises(ValueError):
            find_approval(batch, record, turns)
    fake.request.assert_not_called()


def test_chat_and_page_share_one_confirmation(scenario,monkeypatch):
    from tools import video_chat as chat
    c,fake,url,_=scenario
    batch=url.split('/')[-1]
    token=re.search(r'name="confirm"\s+value="([^"]+)"',c.get(url).text)[1]
    path='/api/video-review/chat/'+batch
    fake.request.return_value=dict(submit_id='mock')
    monkeypatch.setattr(chat,'messages',lambda *_:_turns(url,'你直接出片吧'))
    proof=chat.check(batch,'codex','main')
    nonce,_=chat.issue(batch,proof)
    assert c.post(path,json={"quote":"出片"},headers={'Origin':ORIGIN}).status_code==403
    assert c.post(path,content=nonce,headers=HEADERS).status_code==403
    response=c.post(path,content=nonce,headers={'Origin':ORIGIN})
    assert response.status_code==200,response.text
    assert c.post(path,content=nonce,headers={'Origin':ORIGIN}).status_code==409
    assert c.post(url,data=dict(confirm=token),headers=HEADERS).status_code==200
    assert fake.request.call_count==2
    result = c.get(url)
    assert '聊天明确出片' in result.text and '已提交 2/2 条' in result.text
    assert 'Refresh' not in result.headers


def test_upload_recovery_only_confirmed_failure(scenario,monkeypatch):
    from tools import video_chat as chat
    c,fake,url,_=scenario
    batch=url.split('/')[-1]
    path='/api/video-review/chat/'+batch
    fake.request.side_effect=TimeoutError('unknown')
    token=re.search(r'name="confirm"\s+value="([^"]+)"',c.get(url).text)[1]
    assert c.post(url,data=dict(confirm=token),headers=HEADERS).status_code==200
    monkeypatch.setattr(chat,'messages',lambda *_:_turns(url,'出片'))
    proof=chat.check(batch,'codex','main',resume=True)
    def submit():
        nonce,_=chat.issue(batch,proof)
        return c.post(path,content=nonce,headers={'Origin':ORIGIN})
    fake.request.side_effect=None
    fake.request.return_value={'state':'unknown'}
    assert submit().status_code==409
    assert fake.upload.call_count==1
    fake.request.side_effect=[dict(state='upload_failed',submit_id='original'),dict(submit_id='recovered'),dict(submit_id='next')]
    assert submit().status_code==200
    assert '已提交 · recovered' in c.get(url).text
    assert submit().status_code==409
    assert fake.upload.call_count==3



def test_retake_requires_two_explicit_turns_and_exact_episode_link(scenario):
    from tools.video_chat import find_approval
    _, fake, url, _ = scenario
    batch = url.split('/')[-1]
    record = dict(review.load(batch), created='2099-12-31T23:59:30+00:00',
                  episode={'key':['drama', 'ep01']})

    def pair(before, after, *changes):
        intro = _turns(url, before)[1]
        intro.update(id='order', time='2099-12-31T23:59:00+00:00')
        return [intro, *_turns(url, *changes, after)]

    turns = pair('按这版再出片一下', '好的，重拍吧')
    proof = find_approval(batch, record, turns)
    assert proof['order']['message_id'] == 'order'
    assert proof['quote'] == '好的，重拍吧'
    for invalid in [
        turns[1:], turns[:1], pair('重拍吧', '好的，重拍吧'),
        pair('按这版再出片一下', '好的'), pair('再出片吧', '重拍吗？'),
        pair('如果通过，再出片吧', '重拍吧'),
        pair('再出片吧', '重拍吧', '换掉第二条'),
        pair('再出片吧', '重拍吧', '先别拍'),
        [dict(turns[0], truncated=True), *turns[1:]],
        [dict(turns[0], session_id='codex:other'), *turns[1:]],
        [dict(turns[0], time='2099-12-30T00:00:00+00:00'), *turns[1:]],
    ]:
        with pytest.raises(ValueError):
            find_approval(batch, record, invalid)
    fake.request.assert_not_called()



def test_home_reports_each_file_without_hiding_other_assets(tmp_path, monkeypatch):
    import hashlib
    from types import SimpleNamespace
    monkeypatch.setattr(review, "ROOT", tmp_path)
    item = SimpleNamespace(path="ai_videos/demo/room.blend", sha256=hashlib.sha256(b"original").hexdigest())
    target = tmp_path / item.path
    target.parent.mkdir(parents=True)
    assert route._file_state(item) == "missing"
    target.write_bytes(b"original")
    assert route._file_state(item) == "ready"
    target.write_bytes(b"changed")
    assert route._file_state(item) == "invalid"
    item.path = "ai_videos/demo/../room.blend"
    assert route._file_state(item) == "invalid"
