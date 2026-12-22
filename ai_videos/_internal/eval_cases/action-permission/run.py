import json
from pathlib import Path
import re


def inspect_text(text):
    m = re.fullmatch('本轮(?P<who>[\\u4e00-\\u9fff]{1,8})只准用(?P<a>「[\\u4e00-\\u9fff]{1,16}」(?:、「[\\u4e00-\\u9fff]{1,16}」)*)。本轮(?P=who)依次做(?P<b>「[\\u4e00-\\u9fff]{1,16}」(?:、「[\\u4e00-\\u9fff]{1,16}」)*)。', text.strip())
    if not m:
        raise ValueError('不适用或内容不明确，请另审')
    groups = [s.split('、') for s in (m['a'],m['b'])]
    return set(groups[1]) <= set(groups[0])


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({s: inspect_text(json.loads((root / s / 'input.json').read_text('utf8'))['text']) for s in ('before', 'after')}))
