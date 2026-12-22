from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_video import ROOT, NativeVideoProduction


SOURCE = '''总规则
镜头：V01 测试
设计时长：中文估算10秒，英文估算10秒
首帧：keyframes/V01.png
画面动作：动作
摄影：摄影
调度：调度，音乐缓收
分拍：分拍
特效：无
静帧：无
转场：下一镜
科学：科学
分段生成安排：略
原生配音声样：略
台词：略
'''


def make_production(tmp_dir: Path) -> NativeVideoProduction:
    episode = tmp_dir / 'episode'
    (episode / 'storyboard/video_prompts/en').mkdir(parents=True)
    (episode / 'storyboard/video_prompts/V01.txt').write_text(SOURCE, encoding='utf-8')
    (episode / 'storyboard/video_prompts/en/V01.txt').write_text(SOURCE, encoding='utf-8')
    (episode / 'storyboard/diagrams').mkdir()
    (episode / 'storyboard/diagrams/V38.png').write_bytes(b'placeholder')
    manifest = '''{
      "version": "test-native-v1",
      "followup": 187,
      "generation_authorization": "fixture only; no submission",
      "shots": [
        {"id":"V01","visual_route":"seedance","video_prompt":"storyboard/video_prompts/V01.txt",
         "video_prompt_en":"storyboard/video_prompts/en/V01.txt",
         "voice_references":{"zh":{"阿凯":"cast/kai/voice_zh.wav"},"en":{"阿凯":"cast/kai/voice_en.wav"}},
         "segment_timings":{
           "zh":[{"start":0,"end":5,"lines":[{"speaker":"阿凯","text":"第一句","start":0.6,"end":2.0}]},
                 {"start":5,"end":11,"lines":[{"speaker":"阿凯","text":"第二句","start":5.0,"end":6.0}]}],
           "en":[{"start":0,"end":5,"lines":[{"speaker":"阿凯","text":"English sentence","start":0.6,"end":3.0}]}]}},
        {"id":"V38","visual_route":"web","video_prompt":"storyboard/video_prompts/V01.txt",
         "video_prompt_en":"storyboard/video_prompts/en/V01.txt",
         "voice_references":{"zh":{},"en":{}},
         "segment_timings":{"zh":[{"start":0,"end":13,"lines":[]}],"en":[{"start":0,"end":13,"lines":[]}]}}
      ]
    }'''
    manifest = manifest.replace('"storyboard/video_prompts', f'"{episode.relative_to(ROOT).as_posix()}/storyboard/video_prompts')
    (episode / 'storyboard/native_audio_manifest.json').write_text(manifest, encoding='utf-8')
    (episode / 'storyboard/shot_plan.json').write_text('''{"scenes":[{"id":"s1","location":"测试","time":"日内","shots":[
      {"id":"V01","title":"测试镜","cast":["林","阿凯"]},
      {"id":"V38","title":"片尾","cast":[]}
    ]}]}''', encoding='utf-8')
    return NativeVideoProduction(episode)


def test_compile_isolates_segments_and_languages() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        state = production.compile()
        assert state['segments_planned'] == 5
        assert state['segments_submitted'] == 0
        assert state['version'] == 'test-native-v1'
        assert state['followup'] == 187
        assert state['authorization'] == 'fixture only; no submission'
        first = (production.episode / 'renders/production720p/V01/zh/segment_01/prompt.txt').read_text(encoding='utf-8')
        second = (production.episode / 'renders/production720p/V01/zh/segment_02/prompt.txt').read_text(encoding='utf-8')
        english = (production.episode / 'renders/production720p/V01/en/segment_01/prompt.txt').read_text(encoding='utf-8')
        silent = (production.episode / 'renders/production720p/V38/zh/segment_01/prompt.txt').read_text(encoding='utf-8')
        _, zh_voices = production.references(next(segment for segment in production.segments() if segment.key == 'V01/zh/segment_01'))
        _, en_voices = production.references(next(segment for segment in production.segments() if segment.key == 'V01/en/segment_01'))
        assert '第一句' in first and '第二句' not in first
        assert '第二句' in second and '第一句' not in second
        assert '0.00–1.00秒' in second
        assert zh_voices['阿凯'].name == 'voice_zh.wav'
        assert 'English sentence' in english and en_voices['阿凯'].name == 'voice_en.wav'
        assert '@音频' not in silent and '无配乐' in silent


def test_compile_can_limit_language_and_separate_segment_actions() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.manifest['submission_languages'] = ['zh']
        production.manifest['shots'][0]['segment_actions'] = {'zh': ['第一段独立动作', '第二段独立动作']}
        state = production.compile()
        assert state['segments_planned'] == 3
        first = (production.episode / 'renders/production720p/V01/zh/segment_01/prompt.txt').read_text(encoding='utf-8')
        second = (production.episode / 'renders/production720p/V01/zh/segment_02/prompt.txt').read_text(encoding='utf-8')
        assert '第一段独立动作' in first and '第二段独立动作' not in first
        assert '第二段独立动作' in second and '第一段独立动作' not in second


def test_pronunciation_notes_follow_segment_dialogue() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.save(production.episode / 'pronunciation.json', {
            'version': 1,
            'terms': [{'id': 'term', 'lang': 'zh', 'display': '第二句', 'spoken': 'test',
                       'asr_forms': ['第二句'], 'shots': ['V01'], 'speakers': ['林', '阿凯']}],
            'no_terms_reason': '', 'pilots': {}})
        segments = production.segments()
        first = next(segment for segment in segments if segment.key == 'V01/zh/segment_01')
        second = next(segment for segment in segments if segment.key == 'V01/zh/segment_02')
        assert '发音提示' not in production.prompt(first)
        second_prompt = production.prompt(second)
        assert '第二句读作test' in second_prompt
        assert '说话者：阿凯。' in second_prompt
        assert '林, 阿凯' not in second_prompt


def test_checklist_preflight_failure_does_not_mark_unknown_submission() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        segment = production.segments()[0]
        task = {'key': segment.key}
        production.pilot_signature = lambda lang: 'fixture-signature'
        production.service = lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError('tools.production_checklist.ChecklistError: evidence changed'))
        production.submit(segment, task)
        assert task['status'] == 'pending'
        assert 'submit_id' not in task
        assert 'preflight_error' in task


def test_continuation_requires_downloaded_frame_before_submit() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.compile()
        segment = next(segment for segment in production.segments() if segment.key == 'V01/zh/segment_02')
        with pytest.raises(RuntimeError, match='参考文件不存在'):
            production.service(segment, 'multimodal2video')


def test_receipt_parser_recovers_json_after_cli_logs() -> None:
    receipt = NativeVideoProduction.parse_receipt('\nSLOW SQL\n{"submit_id":"abc","gen_status":"querying"}\n')
    assert receipt == {'submit_id': 'abc', 'gen_status': 'querying'}


def test_retry_archives_only_the_matching_failed_attempt() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        state = production.compile()
        failed, unknown = state['tasks'][:2]
        failed.update({'status': 'failed', 'submit_id': 'old-id', 'credit_count': 144, 'error': 'known failure'})
        unknown.update({'status': 'unknown', 'submit_id': 'unknown-id'})
        production.write_state(state)
        submission = production.episode / 'renders/production720p/V01/zh/segment_01/submission.json'
        submission.write_text(json.dumps({'stdout': '{"submit_id":"old-id","gen_status":"fail"}'}), encoding='utf-8')

        retried = production.retry({failed['key']: 'old-id'})

        current = retried['tasks'][0]
        assert current['status'] == 'pending'
        assert current['retry_of'] == 'old-id'
        assert 'submit_id' not in current and 'error' not in current
        assert current['previous_attempts'][0]['submit_id'] == 'old-id'
        assert retried['tasks'][1]['submit_id'] == 'unknown-id'
        assert retried['tasks'][1]['status'] == 'unknown'
        assert retried['credit_count_known_total'] == 144
        assert not submission.exists()
        assert (submission.parent / 'attempts/old-id/submission.json').is_file()
        assert len(list((production.episode / 'production_run.backups').glob('*.json'))) == 1


def test_retry_accepts_only_identical_cached_failure_replay() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        state = production.compile()
        failed = state['tasks'][0]
        failed.update({'status': 'failed', 'submit_id': 'old-id', 'receipt': {'gen_status': 'fail', 'reason': 'old'}})
        production.write_state(state)
        submission = production.episode / 'renders/production720p/V01/zh/segment_01/submission.json'
        submission.write_text(json.dumps({'stdout': '{"submit_id":"old-id","gen_status":"fail"}'}), encoding='utf-8')
        production.retry({failed['key']: 'old-id'})

        replay_state = production.load(production.run_path)
        replayed = replay_state['tasks'][0]
        replayed.update({'status': 'failed', 'submit_id': 'old-id', 'receipt': failed['receipt']})
        production.write_state(replay_state)
        submission.write_text(json.dumps({'stdout': '{"submit_id":"old-id","gen_status":"fail"}'}), encoding='utf-8')

        retried = production.retry({failed['key']: 'old-id'})

        current = retried['tasks'][0]
        assert current['status'] == 'pending' and current['retry_of'] == 'old-id'
        assert len(current['previous_attempts']) == 1
        assert not submission.exists()
        assert len(list((submission.parent / 'attempts/old-id').glob('*_replay_submission.json'))) == 1


def test_retry_rejects_mismatched_id_without_changing_state() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        state = production.compile()
        state['tasks'][0].update({'status': 'failed', 'submit_id': 'actual-id'})
        production.write_state(state)
        before = production.run_path.read_bytes()

        with pytest.raises(ValueError, match='明确失败记录不符'):
            production.retry({state['tasks'][0]['key']: 'wrong-id'})

        assert production.run_path.read_bytes() == before


def test_native_timeline_uses_actual_segment_durations() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        state = production.compile()
        for task in state['tasks']:
            task.update({'status': 'completed', 'video': f"{task['key']}/video.mp4", 'video_sha256': 'abc',
                         'media': {'format': {'duration': task['duration_s'] + 0.25}}})
        production.write_state(state)

        timeline = NativeAssembly(production).timeline('zh')

        assert timeline['duration'] == 24.75
        assert [shot['duration'] for shot in timeline['shots']] == [11.5, 13.25]
        assert timeline['shots'][1]['visual_route'] == 'web'
        assert timeline['subtitles'][0]['start'] == 0.63
        assert timeline['subtitles'][1]['start'] == 5.25
        assert timeline['remote_asr'] == 'not_run'


def test_native_timeline_refuses_incomplete_language() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.compile()
        with pytest.raises(ValueError, match='尚有未完成片段'):
            NativeAssembly(production).timeline('zh')


def test_missing_pronunciation_pauses_pending_run_without_submission(monkeypatch) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        def forbidden(*args, **kwargs):
            raise AssertionError('Review blocker must stop before an external submission')
        monkeypatch.setattr(production, 'submit', forbidden)
        assert production.run(max_active=4, once=True) == 1
        state = production.load(production.run_path)
        assert not state['segments_submitted']
        assert any('pronunciation.json' in task.get('review_blocker', '') for task in state['tasks'])


def test_pilot_timeline_can_be_assembled_before_the_batch_is_complete() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.save(production.episode / 'pronunciation.json', {
            'version': 1, 'terms': [], 'no_terms_reason': 'test fixture without technical terms',
            'pilots': {'zh': {'keys': ['V01/zh/segment_01'], 'review': 'reviews/pilot'}}})
        state = production.compile()
        first = state['tasks'][0]
        first.update({'status': 'completed', 'video': 'pilot.mp4', 'video_sha256': 'fixture',
                      'media': {'format': {'duration': 5.25}}})
        production.write_state(state)
        timeline = NativeAssembly(production).timeline('zh', pilot=True)
        assert timeline['duration'] == 5.25
        assert [shot['id'] for shot in timeline['shots']] == ['V01']
        assert timeline['shots'][0]['segments'][0]['key'] == 'V01/zh/segment_01'
        assert len(timeline['subtitles']) == 1
        with pytest.raises(ValueError, match='未完成片段'):
            NativeAssembly(production).timeline('zh')


def test_pilot_signature_is_available_before_continuation_frame_and_binds_voice(monkeypatch) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.save(production.episode / 'pronunciation.json', {
            'version': 1, 'terms': [], 'no_terms_reason': 'test fixture',
            'pilots': {'zh': {'keys': ['V01/zh/segment_01', 'V01/zh/segment_02'], 'review': 'reviews/pilot'}}})
        stable = production.episode / 'stable.png'
        voice = production.episode / 'voice.wav'
        stable.write_bytes(b'test image fixture')
        voice.write_bytes(b'test voice fixture')
        monkeypatch.setattr(production, 'references', lambda segment: (
            [stable if segment.number == 1 else production.episode / 'not-yet-generated.png', stable], {'阿凯': voice}))
        signature = production.pilot_signature('zh')
        state = production.compile()
        for task in state['tasks']:
            if task['lang'] == 'zh' and task['shot'] == 'V01':
                task.update(status='completed', pilot_input_signature=signature)
        production.write_state(state)
        assert production.verified_pilot_signature('zh') == signature
        voice.write_bytes(b'different voice fixture')
        assert production.pilot_signature('zh') != signature
        from tools.edu_native_review import NativeReviewError
        with pytest.raises(NativeReviewError, match='当前提交资料'):
            production.verified_pilot_signature('zh')


def test_kai_short_name_uses_identity_and_voice_references() -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        production.shots['V01']['cast'] = ['林', '凯']
        production.manifest['shots'][0]['voice_references'] = {
            'zh': {'凯': 'cast/kai/voice_zh.wav'},
            'en': {'阿凯': 'cast/kai/voice_en.wav'},
        }
        for part in production.manifest['shots'][0]['segment_timings']['zh']:
            for line in part['lines']:
                line['speaker'] = '凯'
        production.compile()
        prompt = (production.episode / 'renders/production720p/V01/zh/segment_01/prompt.txt').read_text(encoding='utf-8')
        segment = next(segment for segment in production.segments() if segment.key == 'V01/zh/segment_01')
        images, voices = production.references(segment)
        assert '@图片3是凯的身份与服装参考' in prompt
        assert '凯（@音频1）' in prompt
        assert images[2].name == 'turnaround.png'
        assert voices['凯'].name == 'voice_zh.wav'


def test_upload_image_uses_bounded_ascii_jpeg() -> None:
    from PIL import Image
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        production = make_production(Path(folder))
        source = production.episode / '首帧.png'
        Image.new('RGB', (2000, 1000), (120, 80, 60)).save(source)
        uploaded = production.upload_image(source)
        assert uploaded.suffix == '.jpg'
        assert uploaded.name.isascii()
        with Image.open(uploaded) as image:
            assert max(image.size) <= 1536
            assert image.format == 'JPEG'
        assert uploaded.parent.name == '_references'
