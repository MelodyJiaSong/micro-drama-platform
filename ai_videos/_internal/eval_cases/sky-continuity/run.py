import json
from pathlib import Path
import re


def inspect_text(text):
    m = re.fullmatch('同地同时拍同一片天空。(?:远景|正拍)，(?P<a>乌云满天|晴朗无云|万里无云|浓云遮满天空)。反打，(?P<b>乌云满天|晴朗无云|万里无云|浓云遮满天空)。', text.strip())
    if not m:
        raise ValueError('不适用或内容不明确，请另审')
    clear = {'晴朗无云', '万里无云'}
    return (m['a'] in clear) == (m['b'] in clear)


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({s: inspect_text(json.loads((root / s / 'input.json').read_text('utf8'))['text']) for s in ('before', 'after')}))
