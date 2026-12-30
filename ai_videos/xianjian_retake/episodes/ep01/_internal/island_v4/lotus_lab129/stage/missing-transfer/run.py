"""Deterministic checks for calibrated blocking plates and explicit shooting instructions."""
from pathlib import Path
import json
import re
from PIL import Image


def compare_marks(left: Image.Image, right: Image.Image, rule: str) -> bool:
    colors = {"body": "#246680", "item": "#cc6031", "mark": "#f0b431", "anchor": "#525c67"}

    def box(im: Image.Image, key: str) -> tuple[int, int, int, int]:
        rgb = bytes.fromhex(colors[key][1:])
        points = [(x, y) for y in range(im.height) for x in range(im.width)
                  if im.getpixel((x, y)) == tuple(rgb)]
        if not points:
            raise ValueError("校准标记不可见，需复核")
        xs, ys = zip(*points)
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1

    def height(im: Image.Image, key: str) -> int:
        _, t, _, b = box(im, key)
        return b - t

    def center(im: Image.Image, key: str) -> float:
        l, _, r, _ = box(im, key)
        return (l + r) / 2

    def side(im: Image.Image) -> bool:
        offset = center(im, "item") - center(im, "body")
        badge = center(im, "mark") - center(im, "body")
        if min(abs(offset), abs(badge)) < 4:
            raise ValueError("无法分辨身体左右")
        return offset * badge > 0

    def spans(im: Image.Image, key: str) -> int:
        color = tuple(bytes.fromhex(colors[key][1:]))
        cols = sorted({x for x in range(im.width) if any(im.getpixel((x, y)) == color for y in range(im.height))})
        if not cols:
            raise ValueError("没有可测对象")
        return 1 + sum(b > a + 1 for a, b in zip(cols, cols[1:]))

    if rule in {"grip-side", "bag-side"}:
        return side(left) == side(right)
    if rule == "relative-height":
        a = height(left, "body") * height(right, "anchor")
        b = height(right, "body") * height(left, "anchor")
        return 20 * abs(b - a) <= a
    if rule == "fixed-pair":
        def gap(im: Image.Image) -> float:
            return (center(im, "item") - center(im, "anchor")) / height(im, "anchor")
        return abs(gap(left) - gap(right)) <= .05
    if rule in {"debris-reset", "path-insert"}:
        return spans(left, "item") == spans(right, "item")
    if rule == "guide-spill":
        if left.size != right.size:
            raise ValueError("须同机位对齐")
        marker = tuple(bytes.fromhex(colors["item"][1:]))
        mask = [i for i, px in enumerate(left.get_flattened_data()) if px == marker]
        if len(mask) < 100:
            raise ValueError("位置色标不完整")
        values = right.get_flattened_data()
        return sum(values[i] == marker for i in mask) * 10 < len(mask) * 9
    raise ValueError("不支持的测量")


def compare_prompt(text: str, rule: str) -> bool:
    def one(key: str) -> str:
        hits = re.findall(rf"(?:^|[。；\n]){re.escape(key)}([^。；\n]+)", text)
        if len(hits) != 1:
            raise ValueError("需要唯一明确的动作或状态")
        return hits[0].strip()

    if rule == "action-twice":
        return one("前镜已完成") != one("后镜再次从头做")
    if rule == "route-cut":
        return one("前镜落脚在") == one("后镜起步于")
    if rule == "missing-transfer":
        chain = one("依次拍到").split("、")
        take, use = one("必须先拍到"), one("再拍到")
        return chain.count(take) == chain.count(use) == 1 and chain.index(take) < chain.index(use)
    if rule == "foley-hit":
        action, cue = one("动作"), one("同步声")
        if action not in {"碰到", "未碰到"} or cue not in {"碰撞声", "只有掠空声"}:
            raise ValueError("接触状态或声音不明确")
        return not (action == "未碰到" and cue == "碰撞声")
    raise ValueError("未知规则")


def run_pair(folder: Path, rule: str) -> bool:
    if (folder / "picture.png").is_file():
        with Image.open(folder / "reference.png") as a, Image.open(folder / "picture.png") as b:
            return compare_marks(a.convert("RGB"), b.convert("RGB"), rule)
    return compare_prompt(json.loads((folder / "input.json").read_bytes())["text"], rule)


def check(folder):
    return run_pair(folder, 'missing-transfer')

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
