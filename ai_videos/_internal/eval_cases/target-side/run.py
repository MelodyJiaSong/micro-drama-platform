import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


import re

CLAUSE = re.compile('固定机位，按画面左右。引导[^。]+前往(?P<target>[^。]+)。(?P=target)在画面([左右])侧。[^。]+伸手指向画面([左右])侧。')


def inspect_text(text):
    found = CLAUSE.fullmatch(text.strip())
    if not found:
        raise ValueError("未确认同一对象或适用前提，须复核原文")
    _, first, second = found.groups()
    return first == second


def check(folder):
    return inspect_text(read(folder / "input.json")["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
