from types import SimpleNamespace

import pytest

from tools import gen_bg_images as bg
from tools import image_engine as engines
from tools import service_request


@pytest.fixture(autouse=True)
def prevent_remote_access(monkeypatch):
    from tools.media_client import MediaClient
    monkeypatch.setattr(MediaClient, "provider", lambda *a, **kw: pytest.fail("unexpected live service"))


@pytest.mark.parametrize('target,prompt', [
    ('ai_videos/new/2_assets/scenes/continent/bg2/foo.png', 'exterior'),
    ('ai_videos/new/2_assets/background/continent/bg2/foo.png', 'exterior'),
    ('ai_videos/old/_series/scenes/bg2-2/court.png', 'courtyard'),
    ('ai_videos/demo/episodes/ep01/shots/shot01/bg23-1_front.png', 'background'),
    ('ai_videos/demo/episodes/ep01/shots/shot01/reference.png', 'bg23-1_front\nbackground'),
])
def test_forbidden_cli_never_executes(tmp_path, monkeypatch, target, prompt):
    calls = []
    monkeypatch.setattr(service_request.RequestLog, "_remote_cli", lambda *a, **k: calls.append(a))
    with pytest.raises(ValueError, match='禁止 Dreamina'):
        service_request.RequestLog(tmp_path / target).cli(['dreamina', 'text2image', '--prompt', prompt])
    assert not calls


@pytest.mark.parametrize('target,prompt', [
    ('ai_videos/demo/characters/c1/a.png', 'portrait'),
    ('ai_videos/demo/episodes/ep01/scenes/s1/shots/st1/start.png', 'ep1_s1_st1 portrait close-up'),
    ('ai_videos/demo/props/p1/a.png', 'wooden prop'),
    ('ai_videos/demo/music/bgm1.png', 'bgm music art'),
])
@pytest.mark.parametrize('operation', ['text2image', 'image2image'])
def test_dreamina_never_makes_any_image(tmp_path, monkeypatch, operation, target, prompt):
    # 所有图片都应在发起外部调用之前拒绝。
    calls = []
    monkeypatch.setattr(service_request.RequestLog, "_remote_cli", lambda *a, **k: calls.append(a))
    log = service_request.RequestLog(tmp_path / target)
    with pytest.raises(ValueError, match='禁止 Dreamina'):
        log.cli(['dreamina', operation, '--prompt=' + prompt])
    assert not calls
    assert not log.path.exists()


@pytest.mark.parametrize("operation", ["query_result", "user_credit"])
def test_old_job_queries_stay_audited_without_real_service(tmp_path, monkeypatch, operation):
    from tools.media_client import MediaClient
    calls = []
    log = service_request.RequestLog(tmp_path / "ai_videos/demo/episodes/ep01/x")

    def provider(self, module, method, args, kwargs):
        assert '"event": "request"' in log.path.read_text(encoding="utf-8")
        calls.append((module, method, args))
        return {"returncode": 0, "stdout": "ok", "stderr": ""}

    monkeypatch.setattr(MediaClient, "provider", provider)
    log.cli(["dreamina", operation])
    assert calls == [("transport", "dreamina", (operation,))]
    assert '"event": "result"' in log.path.read_text(encoding="utf-8")


def test_ungated_video_is_audited_and_never_calls_the_service(tmp_path, monkeypatch):
    from tools.media_client import MediaClient
    from tools.production_checklist import ChecklistError

    monkeypatch.setattr(MediaClient, "provider", lambda *args: pytest.fail("unauthorized remote call"))
    log = service_request.RequestLog(tmp_path / "ai_videos/demo/episodes/ep01/scenes/ep01_s1/shots/st1/take.mp4")
    with pytest.raises(ChecklistError):
        log.cli(["dreamina", "multimodal2video", "--prompt=x"])
    audit = log.path.read_text(encoding="utf-8")
    assert '"event": "request"' in audit and '"event": "error"' in audit
    assert '"event": "result"' not in audit


def _failing(calls, name, err):
    def run(*args):
        calls.append(name)
        raise err
    return run


def test_auto_never_calls_elevenlabs_and_fails_without_fallback(tmp_path, monkeypatch):
    """2026-11-08 用户：出图一律 Codex，没有用户允许不用 ElevenLabs（chuanyue_yiri follow-up 036）。"""
    job = SimpleNamespace(dir=tmp_path, plate=True, name='bg2')
    calls = []
    monkeypatch.setattr(bg, 'Job', lambda _: job)
    monkeypatch.setattr(bg, 'plan_for', lambda *args: (engines.CODEX, 'court', []))
    monkeypatch.setattr(bg, '_elevenlabs', _failing(calls, 'elevenlabs', TimeoutError('should not be called')))
    monkeypatch.setattr(bg, '_codex', _failing(calls, 'codex', TimeoutError('outcome unknown')))
    with pytest.raises(TimeoutError):
        bg.generate(job, None, engines.AUTO)
    assert calls == ['codex']   # 只用 Codex；失败就报出，不换 ElevenLabs、不退即梦


def test_scene_generation_stops_at_first_success(tmp_path, monkeypatch):
    job = SimpleNamespace(dir=tmp_path, plate=True, name='bg2')
    calls = []
    monkeypatch.setattr(bg, 'Job', lambda _: job)
    monkeypatch.setattr(bg, 'plan_for', lambda *args: (engines.CODEX, 'court', []))
    monkeypatch.setattr(bg, '_codex', lambda *args: calls.append('codex'))
    monkeypatch.setattr(bg, '_elevenlabs', lambda *args: calls.append('elevenlabs'))
    bg.generate(job, None, engines.AUTO)
    assert calls == ['codex']


def test_explicit_dreamina_rejected_before_scene_planning(tmp_path, monkeypatch):
    job = SimpleNamespace(dir=tmp_path, plate=False)
    monkeypatch.setattr(bg, 'Job', lambda _: job)
    monkeypatch.setattr(bg, 'plan_for', lambda *args: pytest.fail('should not plan a forbidden job'))
    with pytest.raises(ValueError, match='禁止 Dreamina'):
        bg.generate(job, None, "dreamina")


def test_engine_resolution_selects_exactly_one_provider():
    assert engines.CHOICES == (engines.AUTO, engines.CODEX, engines.ELEVENLABS)
    assert engines.resolve() == engines.resolve(engines.AUTO) == engines.CODEX
    assert engines.resolve(engines.CODEX) == engines.CODEX
    assert engines.resolve(engines.ELEVENLABS) == engines.ELEVENLABS
    with pytest.raises(ValueError, match="禁止 Dreamina"):
        engines.resolve("dreamina")
    with pytest.raises(ValueError, match="未知引擎"):
        engines.resolve("kling")


def test_episode_scene_cannot_be_used_as_background_root(tmp_path):
    assert bg.scenes_root(tmp_path / "background" / "bg1") == tmp_path / "background"
    with pytest.raises(SystemExit, match="background"):
        bg.scenes_root(tmp_path / "episodes/ep01/scenes/s1")


@pytest.mark.parametrize('target', ['ai_videos/demo/scenes/bg2/a.png', 'ai_videos/demo/props/p1/a.png'])
def test_direct_logged_image_api_cannot_bypass_cli_guard(tmp_path, target):
    log = service_request.RequestLog(tmp_path / target)
    with pytest.raises(ValueError, match='禁止 Dreamina'):
        log.invoke('dreamina', 'POST /image/generate', {'prompt': 'abbey'}, lambda: pytest.fail('forbidden API call'))


def test_routing_key_line_not_sent(tmp_path):
    # dota_yingxiong follow-up 053：首行目录名常带原名（如「bg33_恶魔遗物」），只给人看，不发给模型
    d = tmp_path / 'background' / 'zone' / 'bg33_恶魔遗物'
    d.mkdir(parents=True)
    (d / 'bg33_恶魔遗物.md').write_text(
        '# 卡\n\n```text\nbg33_恶魔遗物\n参考: `bg1_x/bg1_x.png(世界基调)=>@`\n[主体]\n灰白退台石塔\n比例: 16:9\n```\n',
        encoding='utf-8')
    sent = bg.Job(d).send(with_neg=False)
    assert '恶魔遗物' not in sent and '参考:' not in sent
    assert sent.startswith('[主体]')
