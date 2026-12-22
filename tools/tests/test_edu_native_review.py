import subprocess
from pathlib import Path

import pytest

from tools.edu_native_review import NativeMediaReview, NativeReviewError


def fixture(tmp_path):
    review = NativeMediaReview(tmp_path)
    review.save(tmp_path / 'pronunciation.json', {
        'version': 1, 'terms': [{'id': 'ldl', 'lang': 'zh', 'display': 'LDL', 'spoken': 'L D L',
                                'asr_forms': ['LDL'], 'shots': ['B'], 'speakers': ['讲者']}],
        'no_terms_reason': '', 'pilots': {'zh': {'keys': ['B/zh/segment_01'], 'review': 'reviews/pilot'}}})
    movie = tmp_path / 'candidate.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=size=64x64:rate=4:duration=4',
                    '-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono', '-t', '4', '-c:v', 'libx264',
                    '-c:a', 'aac', str(movie)], check=True)
    review.save(tmp_path / 'timeline.json', {'lang': 'zh', 'shots': [
        {'id': key, 'offset': index, 'duration': 1, 'source': 'candidate.mp4'}
        for index, key in enumerate('ABCD')],
        'subtitles': [{'shot': 'B', 'text': 'LDL'}]})
    return review


def test_gate_allows_pilot_only_and_rejects_unknown_language(tmp_path):
    review = fixture(tmp_path)
    review.allow_submit('B/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError, match='原生试片未验'):
        review.allow_submit('A/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError, match='缺代表'):
        review.allow_submit('A/en/segment_01', 'signature')
    spec = review.lexicon()
    spec['terms'][0]['silently_unused_option'] = True
    review.save(tmp_path / 'pronunciation.json', spec)
    with pytest.raises(NativeReviewError, match='术语须含'):
        review.lexicon()


def test_prepare_expands_neighbors_and_detects_overlapping_source_reuse(tmp_path):
    review = fixture(tmp_path)
    package = review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/cut', ['B'])
    assert package['scope'] == ['A', 'B', 'C']
    assert len(package['frames']) == 9
    assert len(package['duplicates']) == 6
    assert package['checks']['listening'] == 'not_reviewed'
    assert review.current(tmp_path / '_internal/reviews/cut') == package
    with pytest.raises(NativeReviewError, match='已存在'):
        review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/cut', ['B'])
    with pytest.raises(NativeReviewError, match='不能拿别的成片'):
        review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/wrong-pilot', [], pilot_keys=['B/zh/segment_01'])


def test_remote_asr_is_not_listening_and_changed_evidence_invalidates_gate(tmp_path, monkeypatch):
    from tools.media_client import MediaClient
    from tools.service_request import RequestLog
    review = fixture(tmp_path)
    data = review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/cut', ['B'])
    package = tmp_path / '_internal/reviews/cut'
    calls = []

    def remote(self, module, argv):
        calls.append((module, argv))
        review.save(Path(argv[argv.index('--out') + 1]), {
            'http_status': 200, 'source_sha256': data['audio_sha256'],
            'actual_transcription': {'text': 'LDL', 'words': [{'text': 'LDL', 'start': 1.2, 'end': 1.8}]}})

    monkeypatch.setattr(MediaClient, 'provider_cli', remote)
    monkeypatch.setattr(RequestLog, 'resolve', staticmethod(lambda target: tmp_path / 'request_log.md'))
    review.transcribe(package, 'unit-test authorization; no external call')
    assert calls[0][0] == 'creation'
    assert '--keyterms' not in calls[0][1]
    with pytest.raises(NativeReviewError, match='回听'):
        review.gate(package)
    evidence = tmp_path / 'fixture-evidence.txt'
    evidence.write_text('Synthetic unit-test fixture, not a real review.', encoding='utf-8')
    receipt = review.load(package / 'review_template.json') | {
        'by': 'unit-test fixture', 'audio': 'pass', 'visual': 'not_reviewed', 'evidence': evidence.name,
        'reuse_dispositions': {row['id']: 'intentional fixture reuse' for row in data['duplicates']}}
    review.save(tmp_path / 'receipt.json', receipt)
    review.record(package, 'receipt.json')
    review.gate(package, visual=False)
    with pytest.raises(NativeReviewError, match='相邻镜头'):
        review.gate(package)
    receipt['visual'] = 'pass'
    review.save(tmp_path / 'receipt.json', receipt)
    review.record(package, 'receipt.json')
    review.gate(package)
    evidence.write_text('Changed fixture.', encoding='utf-8')
    with pytest.raises(NativeReviewError, match='证据已变化'):
        review.gate(package)


def test_remote_asr_does_not_require_a_term_absent_from_the_shot(tmp_path, monkeypatch):
    from tools.media_client import MediaClient
    from tools.service_request import RequestLog
    review = fixture(tmp_path)
    timeline_path = tmp_path / 'timeline.json'
    timeline = review.load(timeline_path)
    timeline['subtitles'] = [{'shot': 'B', 'text': '这里使用同义解释，没有说出术语原名'}]
    review.save(timeline_path, timeline)
    data = review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/cut', ['B'])

    def remote(self, module, argv):
        review.save(Path(argv[argv.index('--out') + 1]), {
            'http_status': 200, 'source_sha256': data['audio_sha256'],
            'actual_transcription': {'text': '同义解释', 'words': [{'text': '同义解释', 'start': 1.2, 'end': 1.8}]}})

    monkeypatch.setattr(MediaClient, 'provider_cli', remote)
    monkeypatch.setattr(RequestLog, 'resolve', staticmethod(lambda target: tmp_path / 'request_log.md'))
    package = tmp_path / '_internal/reviews/cut'
    review.transcribe(package, 'unit-test authorization; no external call')

    assert review.load(package / 'package.json')['term_flags'] == ['B:dialogue']


def test_reuse_requires_actual_interval_overlap_and_current_material(tmp_path):
    review = fixture(tmp_path)
    rows = [{'shot': key, 'path': 'candidate.mp4', 'in': i, 'out': i + 1, 'note': ''} for i, key in enumerate('ABCD')]
    review.save(tmp_path / 'sources.json', rows)
    data = review.prepare('candidate.mp4', 'timeline.json', 'zh', 'reviews/cut', ['D'], ledger='sources.json')
    assert not data['duplicates']
    assert data['scope'] == ['C', 'D']
    (tmp_path / 'candidate.mp4').write_bytes(b'changed source')
    with pytest.raises(NativeReviewError, match='材料已失效'):
        review.current(tmp_path / '_internal/reviews/cut')


def test_best_effort_override_is_scoped_and_does_not_pass_qc(tmp_path):
    review = fixture(tmp_path)
    review.save(tmp_path / '_internal/reviews/pilot/package.json', {
        'pilot_signature': 'signature', 'pilot_keys': ['B/zh/segment_01'], 'inputs': {},
        'audio': 'candidate.mp4', 'audio_sha256': review.sha(tmp_path / 'candidate.mp4'),
        'checks': {'remote_asr': 'not_run'}})
    override = {
        'version': 1,
        'scope': 'generate_remaining_best_effort_draft',
        'audio_qc_pass': False,
        'not_final_qc': True,
        'user_exact_words': '先都生成出来，然后best effort剪辑，之后一起改',
        'known_issues': [' pronunciation'],
        'allowed_languages': ['zh'],
        'pilot_signatures': {'zh': 'signature'},
    }
    review.save(tmp_path / 'native_generation_override.json', override)
    review.allow_submit('A/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError, match='原生试片未验'):
        review.allow_submit('A/zh/segment_01', 'changed')
    override['pilot_signatures']['zh'] = 'changed'
    review.save(tmp_path / 'native_generation_override.json', override)
    with pytest.raises(NativeReviewError):
        review.allow_submit('A/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError):
        review.gate(tmp_path / '_internal/reviews/pilot')


def test_targeted_revision_override_only_allows_listed_retake(tmp_path):
    review = fixture(tmp_path)
    review.save(tmp_path / '_internal/reviews/pilot/package.json', {
        'pilot_signature': 'signature', 'pilot_keys': ['B/zh/segment_01'], 'inputs': {},
        'audio': 'candidate.mp4', 'audio_sha256': review.sha(tmp_path / 'candidate.mp4'),
        'checks': {'remote_asr': 'not_run'}})
    review.save(tmp_path / 'native_revision_authorization.json', {
        'version': 1, 'scope': 'final_targeted_visual_retake',
        'audio_qc_pass': False, 'not_final_qc': True,
        'user_exact_words': '直接给我剪辑最终版本',
        'allowed_keys': ['A/zh/segment_01'], 'pilot_signatures': {'zh': 'signature'}})

    review.allow_submit('A/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError):
        review.allow_submit('C/zh/segment_01', 'signature')
    with pytest.raises(NativeReviewError):
        review.allow_submit('A/zh/segment_01', 'changed')
    with pytest.raises(NativeReviewError):
        review.gate(tmp_path / '_internal/reviews/pilot')
