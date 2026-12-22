import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


import re


def inspect_text(text):
    m = re.fullmatch('同一句话，视线不变，听者与镜头分开。双人镜头，(?P<speaker>[\\u4e00-\\u9fff]{1,10})看着(?P<target>[\\u4e00-\\u9fff]{1,10})。切近景，(?P=speaker)看着(?P<after>[\\u4e00-\\u9fff]{1,10})。', text.strip())
    if not m:
        raise ValueError('缺少明确前提，回到原文复核')
    if m['target'] in ('镜头', m['speaker']) or m['after'] not in (m['target'], '镜头'):
        raise ValueError('不能确认对象')
    return m['target'] == m['after']


def check(folder):
    return inspect_text(read(folder / 'input.json')['text'])


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ('before', 'after')}))
