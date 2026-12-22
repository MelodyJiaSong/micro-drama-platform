import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


import re

CLAUSE = re.compile('连续两镜，同一件道具，物体本色不变。\\s*[^，。]+，(?P<prop>[^，。]+)主体为([^，。]+)色，系[^，。]+。\\s*[^，。]+，(?P=prop)主体为([^，。]+)色，系[^，。]+。')


def inspect_text(text):
    found = CLAUSE.fullmatch(text.strip())
    if not found:
        raise ValueError("未确认同一对象或适用前提，须复核原文")
    _, first, second = found.groups()
    names = {"褐": "棕", "咖啡": "棕", "大红": "红", "朱红": "红", "藏青": "深蓝"}
    first, second = (names.get(value, value) for value in (first, second))
    if first not in {"黑","白","红","棕","蓝","绿","深蓝","黄","紫"} or second not in {"黑","白","红","棕","蓝","绿","深蓝","黄","紫"}:
        raise ValueError("未知色名，先核对是否同义")
    return first == second


def check(folder):
    return inspect_text(read(folder / "input.json")["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
