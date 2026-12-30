"""只复核明确标出同一切点的规范句式，不给任意自然语言判分。"""
import json
from pathlib import Path
import re


POSE = r"双臂交叉抱胸|双手插在裤袋里"
CUT = re.compile(
    rf"同一瞬间切换机位，双臂全程可见。前镜末帧，(?P<who>[\u4e00-\u9fff]{{1,8}})（(?P<id>[A-Z]\d+)）"
    rf"(?P<exit>{POSE})。后镜首帧，(?P=who)（(?P=id)）(?P<entry>{POSE})。"
    rf"(?:随后，该人物走向门口。)?"
)


def inspect_text(text: str) -> bool:
    frame = CUT.fullmatch(text.strip())
    if not frame:
        raise ValueError("同人、同一切点、可见性或手臂状态未能确认，需复核原文")
    return frame["exit"] == frame["entry"]


def check(folder: Path) -> bool:
    return inspect_text(json.loads((folder / "input.json").read_text(encoding="utf8"))["text"])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
