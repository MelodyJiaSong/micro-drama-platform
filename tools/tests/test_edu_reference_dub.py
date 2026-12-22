from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

from tools import edu_reference_dub as dub
from tools.edu_native_video import ROOT


@pytest.mark.parametrize("model", ["seed_audio", "seed_audio_1.5"])
def test_collect_requires_every_line_and_binds_clone_voice(monkeypatch, model) -> None:
    with tempfile.TemporaryDirectory(dir=ROOT / '.cache') as folder:
        root = Path(folder) / 'episode/audio/reference_dub'
        root.mkdir(parents=True)
        for speaker in dub.SPEAKERS:
            voice_id = 'cloned-lin' if speaker == '林' else 'cloned-kai'
            (root / f'{speaker}_zh.json').write_text(json.dumps({'voice': {'voice_id': voice_id},
                'items': [{'id': speaker, 'text': '测试', 'attempts': [1]}]}), encoding='utf-8')
            wav = root / f'{speaker}_s1.wav'
            wav.write_bytes(speaker.encode('utf-8'))
            record = {'text': '测试', 'model': model, 'voice_id': voice_id,
                      'request_id': 'request', 'job_id': 'job', 'sha256': hashlib.sha256(wav.read_bytes()).hexdigest()}
            (root / f'{speaker}_s1.json').write_text(json.dumps(record), encoding='utf-8')
        monkeypatch.setattr(dub, 'trimmed', lambda path: np.ones(48000))
        takes = dub.collect(Path(folder) / 'episode', 'zh')
        assert len(takes) == 2
        assert {item['model'] for item in takes.values()} == {model}
        assert not dub.matches_seed_audio(model, 'eleven_v4')
        assert not dub.matches_seed_audio(model, 'seed_audio' if model == 'seed_audio_1.5' else 'seed_audio_1.5')
        assert takes['林']['voice_id'] == 'cloned-lin'
        assert takes['阿凯']['voice_id'] == 'cloned-kai'
        assert takes['林']['seconds'] == 1.0
        (root / '林_s1.wav').unlink()
        with pytest.raises(FileNotFoundError):
            dub.collect(Path(folder) / 'episode', 'zh')
