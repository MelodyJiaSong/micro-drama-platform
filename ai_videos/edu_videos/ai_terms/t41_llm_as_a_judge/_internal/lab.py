"""Refresh the offline lesson data from the same artifacts as the narration."""
from pathlib import Path
import base64
import io
import json
import zipfile

topic = Path(__file__).resolve().parents[1]
page = topic / 'practice.html'
guide = (topic / '判分提示词.md').read_text('utf8')
data = json.loads((topic / 'scenes/data.json').read_text('utf8'))
prompt = guide.split(chr(96)*3+'text\n', 1)[1].split(chr(96)*3)[0].strip()
payload = json.loads(guide.split(chr(96)*3+'json\n', 1)[1].split(chr(96)*3)[0])
assert payload['rows'] == data['events'] and payload['comment'] == data['reviews'][0]['comment']
assert [payload['test'][k] for k in ('actual', 'expected')] == data['counts']
assert data['always_pass']['bad'] == 10 and data['always_abstain']['abstained'] == 100
archive = io.BytesIO()
files = ['scenes/data.py','scenes/data.json','判分提示词.md','research.md',
         '_internal/reviews/engineering/judge_input.txt','_internal/reviews/engineering/judge_output.md']
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
    for name in files:
        text = (topic/name).read_text('utf-8-sig')
        if name.endswith('judge_output.md'):
            text = text.split('---',2)[-1].strip()+'\n'
        if name.endswith('.md'):
            text = text.replace('从仓库根目录执行','解压后从实验目录执行').replace('python ai_videos/edu_videos/ai_terms/t41_llm_as_a_judge/scenes/data.py','python scenes/data.py')
            text = text.replace('[交互练习](practice.html)','交互练习')
        z.writestr(zipfile.ZipInfo(name), (topic/name).read_bytes() if name.startswith('scenes/') else text.encode('utf8'), compress_type=zipfile.ZIP_DEFLATED)
    z.writestr(zipfile.ZipInfo('README.md'), (
        '# 模型裁判的第一版\n\n'
        '使用 Python 3.10 或更新版本。解压后在当前目录运行 `python scenes/data.py`。只用标准库，无需密钥。\n\n'
        '代码会在内存里运行 SQL，回放六项中文评审，测试无效引文与弃判，最后重算两组模拟结果。'
        '原始问答保存在 _internal/reviews/engineering 内。按判分提示词中的接口示例接入自己的模型时，请先移除敏感数据。\n'
    ).encode('utf8'))
bundle = dict(data=data, prompt=prompt, payload=payload, zip=base64.b64encode(archive.getvalue()).decode('ascii'))
html = page.read_text('utf8')
tag = '<script id="bundle" type="application/json">'
head, body = html.split(tag)
tail = body.split('</script>',1)[1]
content = json.dumps(bundle, ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
page.write_text(head+tag+content+'</script>'+tail, encoding='utf8', newline='\n')
print('lab', len(data['reviews']), 'items', len(archive.getvalue()),'bytes')
