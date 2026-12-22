import json
from pathlib import Path
import re


def inspect_text(text):
    m = re.fullmatch('(?P<who>[\\u4e00-\\u9fff]{1,8})在(?P<when>[\\u4e00-\\u9fff]{1,9})时禁止(?P<no>微笑|流泪|皱眉|大笑)。特写，(?P=who)在(?P=when)时(?P<yes>紧皱眉头|面色凝重|微笑|流泪|皱眉|大笑)。', text.strip())
    if not m:
        raise ValueError('不适用或内容不明确，请另审')
    return m['no'] != {'紧皱眉头':'皱眉'}.get(m['yes'],m['yes'])


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({s: inspect_text(json.loads((root / s / 'input.json').read_text('utf8'))['text']) for s in ('before', 'after')}))
