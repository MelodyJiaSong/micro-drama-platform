"""只对说明中列明的输入格式做裁决，无法定位时不打分。"""
from pathlib import Path
import json
import re
from PIL import Image, ImageStat


def inspect_text(text: str) -> bool:
    m = re.fullmatch(r"约定全部碎裂：([^。]+)。\n落地后：([^。]+)。", text)
    if m:
        parts = m[1].split("、")
        outcomes = m[2].split("、")
        if len(set(parts)) == len(parts) == len(outcomes) >= 2 and all(parts):
            if all(sum(token in (part + "完好", part + "碎裂") for token in outcomes) == 1 for part in parts):
                return all(part + "碎裂" in outcomes for part in parts)
    raise ValueError("前提不清或措辞超出本测试范围")


def check(folder: Path) -> bool:
    return inspect_text(json.loads((folder / "input.json").read_text(encoding="utf8"))["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
