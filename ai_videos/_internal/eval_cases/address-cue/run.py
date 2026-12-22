import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


import re


def inspect_text(text):
    m = re.fullmatch('要求先转向(?P<target>[\\u4e00-\\u9fff]{1,10})再开口。(?:[\\u4e00-\\u9fff]{1,10})在说“[^”]+”(?P<when>前|后)，从(?P<prior>[\\u4e00-\\u9fff]{1,10})转向(?P=target)。', text.strip())
    if not m:
        raise ValueError('缺少明确前提，回到原文复核')
    if m['prior'] == m['target']:
        raise ValueError('未确认换人')
    return m['when'] == '前'


def check(folder):
    return inspect_text(read(folder / 'input.json')['text'])


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ('before', 'after')}))
