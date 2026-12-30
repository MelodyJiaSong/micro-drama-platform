"""Offline checks for the visual boundaries of a short-drama submission."""
import copy
import json
from unittest.mock import Mock

import pytest
from PIL import Image

from tools import visual_usage as usage
from tools.media_client import MediaClient
from tools.preview_handoff import digest
from tools.reference_use import batch_policy


@pytest.fixture
def pack(tmp_path, monkeypatch):
    source = tmp_path / 'ai_videos/test/episodes/ep03/previews/new/preview.json'
    source.parent.mkdir(parents=True)
    for name, color in [('real.jpg', 'green'), ('cam.png', 'blue'), ('positions.png', 'red'),
                        ('board.webp', 'grey'), ('wide.png', 'white'), ('extra.png', 'pink')]:
        Image.new('RGB', (16, 10), color).save(tmp_path / name)
    for name in ['walk.mp4', 'movie.mp4', 'comparison.mp4', 'study.mp4', 'voice.wav']:
        (tmp_path / name).write_bytes(name.encode())
    monkeypatch.setattr(usage, 'probe', lambda p: {
        'streams': [{'codec_type': 'audio' if p.suffix == '.wav' else 'video', 'duration': '4.0'}]})

    def ref(name, tag, kind='image'):
        return dict(name=name, path=name, sha256=digest(tmp_path / name), tag=tag, kind=kind, role='对应素材')

    group = dict(id='M023', shots=[dict(item=1, staging={'view': '本地机位'})],
                 space=dict(purpose='camera-view', master=dict(tag='本地空景', wide={'path': 'wide.png'}),
                            localReferences=[ref('cam.png', '本地空景'), ref('positions.png', '本地机位')]),
                 inputs=[dict(ref('real.jpg', '@图片1'), role='场景外观 · 写实'),
                         ref('walk.mp4', '@视频1', 'video'), ref('voice.wav', '@音频1', 'audio')])
    data = dict(video='movie.mp4', pairedPreview=dict(path='comparison.mp4'),
                items=[dict(image='board.webp', frames=[dict(original='extra.png')])],
                motionStudy=dict(clips=[{'video': 'study.mp4'}]), seedance=dict(groups=[group]))
    draft = usage.VisualUsage(tmp_path, source, data)
    assert draft.register_previews() == 8
    assert draft.register_previews() == 0
    assert not json.loads(draft.registry.read_bytes())['allowed']
    declared = data['seedance']['visualUsage'] = draft.files
    registry = json.loads(draft.registry.read_bytes())
    for name, purpose in [('real.jpg', 'plate'), ('walk.mp4', 'motion')]:
        assert declared[name]['referenceUse'] is None and declared[name]['purpose'] is None
        declared[name].update(referenceUse=usage.REFERENCE, purpose=purpose)
        registry['allowed'][declared[name]['sha256']] = [purpose]
    draft.registry.write_text(json.dumps(registry))
    source.write_text(json.dumps(data))
    return source, data, group


def test_positive_image_video_and_preview_only(pack, tmp_path):
    source, data, group = pack
    manifest = usage.VisualUsage(tmp_path, source, data)
    manifest.check()
    assert len(manifest.previews()) == 3 and len(manifest.previews('M023')) == 5
    assert [f.get('purpose') for f in manifest.inputs(group)] == ['plate', 'motion', None]
    assert 'referenceUse' not in group['inputs'][0]
    assert manifest.registry == source.parents[2] / '_internal/reference_use.json'
    assert batch_policy(tmp_path, tmp_path / 'ai_videos/test/previews/new/preview.json') == (
        tmp_path / 'ai_videos/test/_internal/reference_use.json')


@pytest.mark.parametrize('name', ['cam.png', 'positions.png', 'board.webp', 'wide.png', 'extra.png',
                                  'movie.mp4', 'study.mp4', 'comparison.mp4'])
def test_renamed_preview_in_alternate_group_blocked_even_if_approved(pack, tmp_path, name):
    source, data, group = pack
    uses = data['seedance']['visualUsage']
    grant = uses[name]
    alias = 'renamed' + (tmp_path / name).suffix
    (tmp_path / alias).write_bytes((tmp_path / name).read_bytes())
    alt = copy.deepcopy(group)
    group['alternatives'] = [alt]
    alt['id'] = 'M023B'
    alt['space'] = {}
    kind = grant['kind']
    purpose = 'plate' if kind == 'image' else 'motion'
    alt['inputs'] = [dict(path=alias, tag='@1', name='新文件', role='已批准', sha256=grant['sha256'], kind=kind)]
    uses[alias] = dict(grant, referenceUse=usage.REFERENCE, purpose=purpose)
    path = batch_policy(tmp_path, source)
    registry = json.loads(path.read_bytes())
    registry['allowed'][grant['sha256']] = [purpose]
    del registry['review'][grant['sha256']]
    path.write_text(json.dumps(registry))
    with pytest.raises(ValueError, match='M023B.*仅预览'):
        usage.VisualUsage(tmp_path, source, data).check()


@pytest.mark.parametrize('target', ['cam.png', 'positions.png'])
def test_st22_calibration_stays_local_despite_real_photo_and_relabel(pack, tmp_path, target):
    source, data, group = pack
    refs = group['space']['localReferences']
    new = refs.pop(0 if target == 'cam.png' else 1)
    new.update(tag='@图片2', role='只取透视，不作材质参考')
    group['inputs'].append(new)
    if target == 'cam.png':
        group['space']['master']['tag'] = new['tag']
    else:
        group['shots'][0]['staging']['view'] = new['tag']
    data['seedance']['visualUsage'][target].update(referenceUse=usage.REFERENCE, purpose='layout')
    with pytest.raises(ValueError, match='M023.*仅预览'):
        usage.VisualUsage(tmp_path, source, data).check()
    path = batch_policy(tmp_path, source)
    registry = json.loads(path.read_bytes())
    del registry['review'][new['sha256']]
    registry['allowed'][new['sha256']] = ['layout']
    path.write_text(json.dumps(registry))
    with pytest.raises(ValueError, match='校准导出'):
        usage.VisualUsage(tmp_path, source, data).check()


@pytest.mark.parametrize('fault', ['unspecified', 'wrong_role', 'wrong_kind', 'no_authority', 'changed',
                                   'stale', 'missing_preview', 'extra', 'unknown_field', 'conflict'])
def test_all_paths_are_explicit_and_frozen(pack, tmp_path, fault):
    source, data, group = pack
    uses = data['seedance']['visualUsage']
    entry = uses['walk.mp4']
    if fault == 'unspecified':
        del entry['referenceUse']
    elif fault == 'wrong_role':
        entry['purpose'] = 'prop'
    elif fault == 'wrong_kind':
        entry['kind'] = 'image'
    elif fault == 'no_authority':
        batch_policy(tmp_path, source).unlink()
    elif fault == 'changed':
        (tmp_path / 'walk.mp4').write_bytes(b'different movie')
    elif fault == 'stale':
        (tmp_path / 'comparison.mp4').write_bytes(b'different comparison')
    elif fault == 'missing_preview':
        del uses['extra.png']
    elif fault == 'extra':
        uses['unknown.mp4'] = entry
    elif fault == 'unknown_field':
        entry['typo'] = True
    else:
        group['inputs'][1]['referenceUse'] = usage.PREVIEW
    with pytest.raises(ValueError):
        usage.VisualUsage(tmp_path, source, data).check()


def test_disguised_video_cannot_bypass_as_audio(pack, tmp_path):
    source, data, group = pack
    group['inputs'][1]['kind'] = 'audio'
    del data['seedance']['visualUsage']['walk.mp4']
    with pytest.raises(ValueError, match='媒体类型'):
        usage.VisualUsage(tmp_path, source, data).check()


def test_audio_board_can_display_exact_approved_original(pack, tmp_path):
    source, data, group = pack
    data.pop('video')
    data['audio'] = 'voice.wav'
    group['space'] = {}
    data['items'] = [dict(image='real.jpg')]
    data['seedance']['visualUsage'] = {k: v for k, v in data['seedance']['visualUsage'].items()
                                     if k in ('real.jpg', 'walk.mp4', 'study.mp4', 'comparison.mp4')}
    usage.VisualUsage(tmp_path, source, data).check()
    data['items'][0]['referenceUse'] = 'review-only'
    with pytest.raises(ValueError, match='用途冲突'):
        usage.VisualUsage(tmp_path, source, data)


def test_media_client_checks_exact_sent_bytes_before_request(tmp_path):
    path = tmp_path / 'file.mp4'
    path.write_bytes(b'fixed')
    original = digest(path)
    client = MediaClient(token='offline')
    client.request = Mock()
    path.write_bytes(b'other')
    with pytest.raises(ValueError, match='未发送'):
        client.upload(path, expected_sha256=original)
    client.request.assert_not_called()
    path.write_bytes(b'fixed')

    def respond(method, url, *, files):
        path.write_bytes(b'other')
        assert method == 'POST' and url == '/v1/assets'
        return files['file'][1].read()

    client.request.side_effect = respond
    assert client.upload(path, expected_sha256=original) == b'fixed'


def test_calibrated_drama_from_originals_to_frozen_review(tmp_path, monkeypatch):
    """Exercise the real checklist, appearance lock, spatial checks and upload selection together."""
    from tools import preview_handoff, video_review
    from tools.production_checklist import ProductionChecklist

    owner = tmp_path / 'ai_videos/original'
    folder = owner / 'episodes/ep03/previews/local'
    source = folder / 'preview.json'
    (folder / 'upload').mkdir(parents=True)
    (owner / 'README.md').write_text('fixture')

    def file(name, content):
        path = folder / name
        path.write_bytes(content)
        return path.relative_to(tmp_path).as_posix(), digest(path)

    def image(name, color, tag, role):
        path = folder / name
        Image.new('RGB', (16, 10), color).save(path)
        return dict(path=path.relative_to(tmp_path).as_posix(), sha256=digest(path), kind='image',
                    name=name, tag=tag, role=role, bytes=path.stat().st_size)

    photo = image('photo.png', 'green', '@图片1', '场景外观 · 真实水面')
    approved = image('art.png', 'green', '@图片1', '锁定外观')
    bg = image('empty.png', 'blue', '本地空景', '场景主图 · 校准')
    pos = image('body.png', 'red', '本地机位', '机位位置图 · 走位')
    wide = image('overview.png', 'white', '总览', '全景校准')
    layout, layout_sha = file('layout.blend', b'fixture')
    movie, movie_sha = file('movie.mp4', b'review cut fixture')
    _, appearance = file('appearance.json', json.dumps({'s34_st22': approved}).encode())
    stage = dict(key='s34_st22', view=pos['tag'], camera='C23', positions='站在水边', contacts={})
    camera = dict(index=1, shot=stage['key'], camera='C23', fixed='set', view={}, enter={}, exit={},
                  contacts={}, eye=[1, 2, 3], target=[0, 0, 0], lens=44,
                  imageSha256=pos['sha256'], backgroundSha256=bg['sha256'])
    export = dict(layoutSha256=layout_sha, appearanceSha256=appearance, anchors=['rock'], geometry='set',
                  wide={'camera': 'wide', 'sha256': wide['sha256']}, shots=[camera])
    calibration, stamp = file('space.json', json.dumps(export).encode())
    master = dict(tag=bg['tag'], layoutSha256=layout_sha, wide=wide, anchors=['rock'],
                  views={'C23': bg['sha256']}, view='C23')
    space = dict(place='bank', layout=layout, sha256=layout_sha, mode='image', purpose='camera-view',
                 master=master, localReferences=[bg, pos], calibration=calibration, calibrationSha256=stamp)
    from tools import seedance_schema as sd
    stage["positions"] = "岸石在左，静水在右。"
    photo.update(asset="bank", assetVersion="1", name="photo.png", purpose="plate", referenceUse=usage.REFERENCE,
                 slot="plate", character=None, usage="只参考水面颜色与质感。")
    from tools.asset_registry import CATALOG, Registry
    catalog = owner / CATALOG
    catalog.parent.mkdir(exist_ok=True)
    catalog.write_text(Registry(schemaVersion="drama-assets/v2", drama="original", packages=[],
        assets=[dict(id="bank", version="1", subject="bank", category="背景", title="河岸",
                     path=photo["path"], sha256=photo["sha256"], kind="image", slot="plate",
                     sources=[], status="current")]).model_dump_json(), encoding="utf8")
    spec = sd.Prompt(id="M023", mode="insert", seconds=4, ratio="16:9",
                     style="真实摄影，保留自然水纹。", negatives=["字幕"], requirements="固定镜头，不要切镜。",
                     shots=[dict(key=stage["key"], actors=[], dialogue=[], positions=stage["positions"],
                                 scene="清晨，河岸边的岩石和水面。", frameZero="水面占满画面右半部。",
                                 camera="平视岸边，固定全景。", light="晨光从左侧掠过水面。",
                                 sound="只有水声，没有音乐。", endFrame="水面重新恢复平静。",
                                 beats=[dict(startMs=0, endMs=4000, movement="固定机位。",
                                             action="微风吹过河面，泛起波纹。")])])
    prefix, bodies, suffix = sd.render(spec, sd.Uploads(inputs=[photo]))
    prompt = [prefix, bodies[0], suffix]
    text, prompt_sha = file('prompt.txt', '\n'.join(prompt).encode())
    group = dict(id='M023', title='岸边', seconds=4, promptPath=text, promptSha256=prompt_sha,
                 prefix=prompt[0], suffix=prompt[2], space=space, inputs=[photo],
                 shots=[dict(item=1, staging=stage, text=prompt[1])])
    data = dict(video=movie, sha256=movie_sha, duration=4, chapters=[dict(id='s34')],
                items=[dict(t=0, end=4, chapter='s34', shot='st22', key=stage['key'], title='岸边')],
                seedance=dict(cutSha256=movie_sha, model='Seedance 2.5', format='16:9 · 720p', groups=[group]))
    group['promptSpec'] = spec.model_dump()
    data['seedance']['schemaVersion'] = sd.VERSION
    draft = usage.VisualUsage(tmp_path, source, data)
    assert draft.register_previews() == 4
    data['seedance']['visualUsage'] = draft.files
    draft.files[photo['path']].update(referenceUse=usage.REFERENCE, purpose='plate')
    registry = json.loads(draft.registry.read_bytes())
    registry['allowed'][approved['sha256']] = ['plate']
    draft.registry.write_text(json.dumps(registry))
    source.write_text(json.dumps(data))
    monkeypatch.setattr(preview_handoff, 'probe', lambda _: {
        'streams': [{'codec_type': k, 'duration': '4'} for k in ('audio', 'video')], 'format': {'duration': '4'}})
    c = ProductionChecklist(tmp_path)
    c.initialize(owner)
    c.bind(owner, [str(source)])
    for check in c.spec['items']:
        c.complete(owner, check['id'], [str(source)], 'unit-test', 'fixture only')
    monkeypatch.setattr(video_review, 'ProductionChecklist', lambda: c)
    monkeypatch.setattr(video_review, 'ROOT', tmp_path)
    monkeypatch.setattr(video_review, 'QUEUE', tmp_path / '.audit/video_review')
    # An otherwise valid collection of loose media is not a registered scene.
    with pytest.raises(ValueError, match="必验失败"):
        video_review.snapshot(source, {'M023': '核对实景'})
    # Test the independent media-freezing and changes-after-approval checks.
    monkeypatch.setattr(video_review, "require_scene_review", lambda *a: None)
    from tools import asset_registry, seedance_audit
    monkeypatch.setattr(seedance_audit, "audit_binding", lambda *a: [dict(label='test', status='passed')])
    monkeypatch.setattr(asset_registry, "check_pointers", lambda *a,**kw: True)
    group["shots"][0].update(part="ep03",characterPackages={})
    source.write_text(json.dumps(data))
    c.bind(owner, [str(source)])
    for check in c.spec["items"]:
        c.complete(owner, check["id"], [str(source)], "unit-test", "mocked scene acceptance only")
    frozen = video_review.snapshot(source, {'M023': '核对实景'})
    batch = video_review.save(frozen)
    plan = video_review.reserve(batch, video_review.fingerprint(video_review.load(batch)))
    video_review.preflight(c, plan, plan['rows'], first=True)
    assert [f['sha256'] for f in plan['rows'][0]['inputs']] == [approved['sha256']]
    local = plan['rows'][0]['previewOnly']
    assert {f['tag'] for f in local} == {'本地空景', '本地机位', ''}
    assert {f['purpose'] for f in local} == {'calibration', 'blocking'}
    (folder / 'body.png').write_bytes(b'changed')
    with pytest.raises(ValueError, match='已审看文件变化'):
        video_review.preflight(c, plan, plan['rows'], first=True)
