import json
from pathlib import Path
import re


def inspect_text(text):
    m = re.fullmatch('切走前必须让观众知道(?P<who>[\\u4e00-\\u9fff]{1,8})是否同意。全段，[\\u4e00-\\u9fff]{1,9}问能否[\\u4e00-\\u9fff]{1,10}，(?P=who)(?P<reply>点头同意|摇头拒绝|开口答应|明确拒绝|毫无回应)，切黑。', text.strip())
    if not m:
        raise ValueError('不适用或内容不明确，请另审')
    return m['reply'] != '毫无回应'


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({s: inspect_text(json.loads((root / s / 'input.json').read_text('utf8'))['text']) for s in ('before', 'after')}))
