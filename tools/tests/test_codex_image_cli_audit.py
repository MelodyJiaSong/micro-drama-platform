import json
import re
from pathlib import Path

import pytest

from tools import codex_image


def test_request_is_durable_with_prompt_and_refs_before_cli_network(tmp_path, monkeypatch):
    owner = tmp_path / 'ai_videos/edu_videos/demo/2026-11-29/03_production/t01_case'
    owner.mkdir(parents=True)
    prompt = owner / 'prompt.txt'
    prompt.write_text('双车型封面，不增加新车型。', encoding='utf-8')
    reference = owner / 'reference.png'
    reference.write_bytes(b'reference-fixture')
    output = owner / 'publishing/manual/cover.png'
    argv = ['--out', str(output), '--prompt-file', str(prompt), '--ref', str(reference)]
    monkeypatch.setattr(codex_image.sys, 'argv', ['codex_image.py', *argv])

    class Client:
        def provider_cli(self, module, actual_argv):
            assert module == 'codex_image' and actual_argv == argv
            events = [json.loads(s) for s in re.findall(r'```json\n(.*?)\n```', (owner / '_internal' / 'request_log.md').read_text(encoding='utf-8'), re.S)]
            assert events[-1]['event'] == 'request'
            assert events[-1]['request']['prompt'] == prompt.read_text(encoding='utf-8')
            assert reference.name in json.dumps(events[-1], ensure_ascii=False)
            return {'returncode': 0, 'stdout': 'fixture.png\n', 'stderr': ''}

    monkeypatch.setattr(codex_image, 'MediaClient', Client)
    assert codex_image.main() == 0
    assert 'result' in (owner / '_internal' / 'request_log.md').read_text(encoding='utf-8')


def test_unwritable_audit_prevents_cli_network(tmp_path, monkeypatch):
    output = tmp_path / 'ai_videos/edu_videos/demo/t01_case/cover.png'
    monkeypatch.setattr(codex_image.sys, 'argv', ['codex_image.py', '--out', str(output), '--prompt', '封面'])

    class BrokenLog:
        def __init__(self, target):
            raise OSError('audit unavailable')

    monkeypatch.setattr(codex_image, 'RequestLog', BrokenLog)
    monkeypatch.setattr(codex_image, 'MediaClient', lambda: pytest.fail('network before durable audit'))
    with pytest.raises(OSError, match='audit unavailable'):
        codex_image.main()
