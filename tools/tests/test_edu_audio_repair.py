from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

from tools import edu_audio_repair as repair
from tools.audio_preview import line_id
from tools.edu_native_video import ROOT


def fixture(tmp_dir: Path, voice_id: str = 'voice-kai') -> Path:
    episode = tmp_dir / 'episode'
    takes_dir = episode / 'audio/reference_dub/lines'
    takes_dir.mkdir(parents=True)
    text = '测试台词'
    identifier = line_id('阿凯', text)
    wav = tmp_dir / 'take.wav'
    wav.write_bytes(b'existing-service-audio')
    takes = {identifier: {'voice_id': voice_id, 'model': 'seed_audio', 'request_id': 'request-1',
                          'wav': wav.relative_to(ROOT).as_posix()}}
    (takes_dir / 'takes.json').write_text(json.dumps(takes), encoding='utf-8')
    spec = {'voices': {'阿凯': {'voice_id': 'voice-kai'}},
            'scenes': [{'id': 's1', 'shots': [{'id': 'V01', 'lines': [{'speaker': '阿凯', 'text': text}]},
                                            {'id': 'V38', 'lines': []}]}]}
    (episode / 'audio/reference_dub/preview_manifest.json').write_text(json.dumps(spec), encoding='utf-8')
    timeline = {'final_duration': 6.0,
                'shots': [{'id': 'V01', 'offset': 0.0, 'duration': 4.0}, {'id': 'V38', 'offset': 4.0, 'duration': 2.0}]}
    (episode / 'production_timeline.json').write_text(json.dumps(timeline), encoding='utf-8')
    return episode


def test_audio_layout_uses_actual_take_duration_without_stretch(monkeypatch) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        episode = fixture(Path(folder))
        monkeypatch.setattr(repair, 'trimmed', lambda path: np.ones(24000, dtype=np.float32) * 0.1)
        mix, subtitles, records, provenance = repair.build_audio(episode, 'zh')
        assert subtitles[0]['start'] == 0.6 and subtitles[0]['end'] == 1.1
        assert subtitles[0]['timing_basis'] == 'actual_service_generated_audio_duration'
        assert len(records) == 1 and records[0]['request_id'] == 'request-1'
        assert provenance['native_video_regenerated'] is False
        assert np.count_nonzero(mix) == 24000


def test_pacing_uses_small_tempo_adjustment_only_when_needed() -> None:
    lead, gap, tempo = repair.pacing(12.064, [13.396])
    assert lead == 0.05 and gap == 0.0
    assert 1.11 < tempo < 1.13
    with pytest.raises(ValueError, match='超过20%'):
        repair.pacing(4.0, [8.0])


def test_audio_layout_rejects_wrong_voice(monkeypatch) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        episode = fixture(Path(folder), voice_id='preview-other-voice')
        monkeypatch.setattr(repair, 'trimmed', lambda path: np.ones(24000, dtype=np.float32))
        with pytest.raises(ValueError, match='音色或模型'):
            repair.build_audio(episode, 'zh')


def test_audio_layout_reuses_versioned_character_preview_takes(monkeypatch) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        episode = fixture(Path(folder))
        reference = episode / 'audio/reference_dub'
        versioned = episode / 'audio/preview/storyboard-av-v4/lines'
        versioned.mkdir(parents=True)
        (versioned / 'takes.json').write_bytes((reference / 'lines/takes.json').read_bytes())
        spec = json.loads((reference / 'preview_manifest.json').read_text(encoding='utf-8'))
        spec['audio_version'] = 'storyboard-av-v4'
        (episode / 'audio/preview_manifest.json').write_text(json.dumps(spec), encoding='utf-8')
        for path in reference.iterdir():
            if path.is_file():
                path.unlink()
        (reference / 'lines/takes.json').unlink()
        monkeypatch.setattr(repair, 'trimmed', lambda path: np.ones(24000, dtype=np.float32) * 0.1)

        _, subtitles, records, provenance = repair.build_audio(episode, 'zh')

        assert subtitles[0]['text'] == '测试台词'
        assert records[0]['voice_id'] == 'voice-kai'
        assert provenance['takes'].endswith('audio/preview/storyboard-av-v4/lines/takes.json')
