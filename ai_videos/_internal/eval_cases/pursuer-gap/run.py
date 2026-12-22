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
    lead = [x(color(f,"008e9a")) for f in frames]
    foe = [color(f,"cb3748",True) for f in frames]
    lip = [color(f,"27435d")[0] for f in frames]
    if len(set(lip)) != 1 or not any(foe):
        raise ValueError("镜头未固定或缺少追兵样本")
    gap = [None if not b else lead[i]-x(b) for i,b in enumerate(foe)]
    entered = next((n for n, pos in enumerate(lead) if pos >= lip[0]), None)
    closing = entered is not None and any(
        gap[i-1] is not None and gap[i] is not None and gap[i]>0
        and lead[i]>lead[i-1] and gap[i-1]-gap[i]>=24
        for i in range(1,entered))
    return {"pass":closing,"hull_x":lead,"entrance":lip[0],"lead_px":gap}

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
