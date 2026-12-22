import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


import re

CLAUSE = re.compile('同步双机位，同一个物件，两处空间互不重叠。\\s*[^，。]+，(?P<prop>[^，。]+)完全收在([^，。]+)内。\\s*[^，。]+，(?P=prop)完全收在([^，。]+)内。')


def inspect_text(text):
    found = CLAUSE.fullmatch(text.strip())
    if not found:
        raise ValueError("未确认同一对象或适用前提，须复核原文")
    _, first, second = found.groups()
    # Only reviewed, disjoint locations, never infer from two different words alone.
    sites = {"背包":"背包", "双肩包":"背包", "抽屉":"抽屉", "衣襟":"衣襟", "腰带外袋":"腰带外袋", "壁柜":"壁柜", "工具箱":"工具箱"}
    if first not in sites or second not in sites:
        raise ValueError("未明确两个位置是否互斥")
    first, second = sites[first], sites[second]
    return first == second


def check(folder):
    return inspect_text(read(folder / "input.json")["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
