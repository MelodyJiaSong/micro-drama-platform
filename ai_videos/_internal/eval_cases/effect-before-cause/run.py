"""只对说明中列明的输入格式做裁决，无法定位时不打分。"""
from pathlib import Path
import json
import re
from PIL import Image, ImageStat


def inspect_text(text: str) -> bool:
    m = re.fullmatch(r"约定：只有「([^」]+)」以后才会「([^」]+)」。\n第一镜：([^。]+)。\n第二镜：([^。]+)。", text)
    if m and m[1] != m[2] and {m[1], m[2]} == {m[3], m[4]}:
        return m[1] == m[3]
    raise ValueError("前提不清或措辞超出本测试范围")


def check(folder: Path) -> bool:
    return inspect_text(json.loads((folder / "input.json").read_text(encoding="utf8"))["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
