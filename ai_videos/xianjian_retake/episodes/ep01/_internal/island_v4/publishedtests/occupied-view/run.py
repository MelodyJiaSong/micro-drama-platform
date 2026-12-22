import json
from pathlib import Path
import re


def inspect_text(text):
    m = re.fullmatch('同一秒，人物(?P<who>[\\u4e00-\\u9fff]{1,8})一直在(?P<place>[\\u4e00-\\u9fff]{1,10})上。反打完整拍到(?P=place)，(?P=place)上(?P<status>有人|无人)。', text.strip())
    if not m:
        raise ValueError('不适用或内容不明确，请另审')
    return m['status'] == '有人'


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({s: inspect_text(json.loads((root / s / 'input.json').read_text('utf8'))['text']) for s in ('before', 'after')}))
