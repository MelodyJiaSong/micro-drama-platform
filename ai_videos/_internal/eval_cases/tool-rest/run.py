"""Use --check and pass the four inputs in story order. Without flags, replay both controls."""
from pathlib import Path
import hashlib
import json
import sys

from PIL import Image, ImageChops

Box = tuple[int,int,int,int]

def inputs(side: Path) -> list[Path]:
    return [side/f"{n:02}.png" for n in range(1, 5)]

def color(frame: Image.Image, rgb: str, optional: bool = False) -> Box | None:
    diff = ImageChops.difference(frame, Image.new("RGB", frame.size, "#"+rgb))
    r,g,b = diff.split()
    mask = ImageChops.lighter(ImageChops.lighter(r,g),b).point([255]+[0]*255)
    area = mask.histogram()[255]
    if area == 0 and optional:
        return None
    if area < 35:
        raise ValueError(f"图中缺少可测色块 {rgb}，不能评分")
    return mask.getbbox()

def x(box: Box) -> float:
    return (box[0]+box[2])/2

def measure(paths: list[Path]) -> dict:
    if len(paths) != 4:
        raise ValueError("须传入四张有序图片")
    frames = []
    for path in paths:
        with Image.open(path) as img:
            if img.size != (480,270) or img.mode != "RGB":
                raise ValueError("需要 480 × 270 RGB 调度图")
            frames.append(img.copy())
    return inspect(frames)

def distance(a: Box,b: Box) -> int:
    return max(0,b[0]-a[2],a[0]-b[2],b[1]-a[3],a[1]-b[3])

def inspect(frames: list[Image.Image]) -> dict:
    gap,rest = [],[]
    for f in frames:
        hand = color(f,"f6ae78")
        tools = [color(f,c) for c in ("087c8d","c75324")]
        table = color(f,"774438")[1]
        gap.append([distance(hand,t) for t in tools])
        rest.append([abs(table-t[3])<=4 for t in tools])
    first = next((i for i,d in enumerate(gap) if d[1]<=5),None)
    clear = first is not None and any(all(rest[i]) and min(gap[i])>12 for i in range(1,first))
    ends = (gap[0][0]<=5 and rest[0]==[False,True] and gap[-1][1]<=5 and rest[-1]==[True,False])
    return {"pass":ends and clear,"hand_gap_px":gap,"tools_on_table":rest}

def main() -> None:
    if len(sys.argv)>1:
        if sys.argv[1] != "--check":
            raise SystemExit("usage: python -I run.py --check FILE ...")
        print(json.dumps(measure([Path(p) for p in sys.argv[2:]])))
        return
    root = Path(__file__).resolve().parent
    for name, expected in json.loads((root/"manifest.json").read_text(encoding="utf8")).items():
        p = root/name
        if p.is_symlink() or not p.resolve().is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError("样本被修改 "+name)
    result = {k: measure(inputs(root/k))["pass"] for k in ("before","after")}
    print(json.dumps(result,sort_keys=True))
    if result != {"before":False,"after":True}:
        raise SystemExit("control mismatch")

if __name__ == "__main__":
    main()
