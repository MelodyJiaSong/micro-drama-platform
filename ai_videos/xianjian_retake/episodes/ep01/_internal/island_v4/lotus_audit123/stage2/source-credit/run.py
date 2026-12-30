"""只对说明中列明的输入格式做裁决，无法定位时不打分。"""
from pathlib import Path
import json
import re
from PIL import Image, ImageStat


def inspect_text(text: str) -> bool:
    m = re.fullmatch(r"依据：摘录「([^」。]+)」。新增演绎「([^」。]+)」。\n画面逐字引文：(.+)。\n演绎：([^。]+)。", text)
    if m and m[1] != m[2] and "无" not in (m[1], m[2]):
        quotes = m[3].split("。")
        extra = [] if m[4] == "无" else [m[4]]
        if sorted(quotes + extra) == sorted([m[1], m[2]]):
            return quotes == [m[1]] and extra == [m[2]]
    raise ValueError("前提不清或措辞超出本测试范围")


def check(folder: Path) -> bool:
    return inspect_text(json.loads((folder / "input.json").read_text(encoding="utf8"))["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
