from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
kit = json.loads((TOPIC / 'publishing/manual/package.json').read_text(encoding='utf-8'))
base = 'http://127.0.0.1:5174'
with urllib.request.urlopen(kit['page_url'], timeout=15) as response:
    assert response.status == 200
with urllib.request.urlopen(base + '/api/file?' + urllib.parse.urlencode({'path': str((TOPIC / 'publishing/manual/package.json').relative_to(ROOT)).replace('\\', '/')}), timeout=15) as response:
    assert response.status == 200
checks = []
for asset in [kit['video'], *kit['covers']]:
    source = ROOT / asset['path']
    expected = hashlib.file_digest(source.open('rb'), 'sha256').hexdigest()
    with urllib.request.urlopen(base + '/api/media?' + urllib.parse.urlencode({'path': asset['path']}), timeout=60) as response:
        digest, size = hashlib.sha256(), 0
        while block := response.read(1024 * 1024):
            digest.update(block)
            size += len(block)
        assert digest.hexdigest() == expected
        checks.append({'file': asset['filename'], 'status': response.status, 'bytes': size, 'sha256': expected})
with urllib.request.urlopen(base + '/api/file?' + urllib.parse.urlencode({'path': kit['text_file']}), timeout=15) as response:
    content = json.loads(response.read())['content']
    assert content.lstrip('\ufeff').replace('\r\n', '\n') == (ROOT / kit['text_file']).read_text(encoding='utf-8-sig')
platform = kit['platforms'][0]
complete = platform['description'] + '\n\n' + ' '.join('#' + tag for tag in platform['topics'])
assert len(platform['title']) <= 30 and 'AI生成/合成' in complete
assert len(kit['chapters'].splitlines()) == 7
assert kit['manual_only'] is True and kit['published'] is False
result = {'page_status': 200, 'package_status': 200, 'downloads': checks,
          'txt': '发布页使用同源data:text/plain动态下载；静态publish.txt已通过/api/file核对全文，/api/media不支持txt属预期类型边界。',
          'component_tests': 'publish-kit.test.tsx · 6 passed，包含完整文案复制及下载契约',
          'ui_interaction': '未复测；Chrome检测到用户输入，已停止原生浏览器操作。',
          'pending_assets': kit['pending_assets'], 'manual_only': True, 'published': False}
(TOPIC / '_internal/publishing264/verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
