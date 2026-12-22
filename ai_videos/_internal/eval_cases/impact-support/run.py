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
    boards = [color(f,"e57721") for f in frames]
    feet = [color(f,"45284f") for f in frames]
    wall = [color(f,"32455c")[0] for f in frames]
    if len(set(wall))!=1:
        raise ValueError("岩壁移动，超出机位范围")
    # Sample the horizontal deck under the boots, not the raised nose.
    deck = [color(f.crop((b[0]+30,0,b[2]-30,270)),"e57721")[1] for f,b in zip(frames,boards)]
    gaps = [w-b[2] for w,b in zip(wall,boards)]
    lift = [d-boot[3] for d,boot in zip(deck,feet)]
    dx = x(feet[2])-x(feet[1])
    supported = all(boards[j][0]<=feet[j][0] and feet[j][2]<=boards[j][2] and abs(lift[j])<=4 for j in (0,1))
    hit = gaps[0]>30 and abs(gaps[1])<=3 and all(abs(g-gaps[1])<=3 for g in gaps[2:])
    return {"pass":supported and hit and lift[2]>=12 and dx>=22 and lift[3]<=-38,
            "wall_gap_px":gaps,"boot_clearance_px":lift,"forward_px":dx}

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
