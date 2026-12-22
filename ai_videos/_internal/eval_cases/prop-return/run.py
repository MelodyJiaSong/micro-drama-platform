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

def inspect(frames: list[Image.Image]) -> dict:
    prop = [color(f,"d64937") for f in frames]
    palm = [color(f,"f6ae78") for f in frames]
    peg = [color(f,"f3c350") for f in frames]
    if len(set(peg))!=1:
        raise ValueError("机位不固定")
    px = [x(b) for b in prop]
    gap = [abs(x(a)-x(b)) for a,b in zip(prop,palm)]
    grip = all(gap[i]<=16 and prop[i][1] < palm[i][1] < prop[i][1]+80 for i in range(3))
    moved = all(px[i]-px[i-1]>=40 for i in (1,2))
    hung = all(abs(px[j]-x(peg[j]))<=5 and abs(prop[j][1]-(peg[j][1]+peg[j][3])/2)<=10 for j in (2,3))
    return {"pass":grip and moved and hung and gap[-1]>20,"prop_x":px,"hand_gap_px":gap,"peg_x":x(peg[0])}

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
