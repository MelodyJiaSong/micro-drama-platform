"""只对说明中列明的输入格式做裁决，无法定位时不打分。"""
from pathlib import Path
import json
import re
from PIL import Image, ImageStat


def read_signal(path: Path) -> list[tuple[bool, ...]]:
    with Image.open(path) as image:
        if image.size != (1000, 320) or image.mode != "RGB" or image.n_frames != 1:
            raise ValueError("四格分镜规格不符")
        gray = image.convert("L")
        def state(x: int) -> bool:
            patch = gray.crop((x - 12, 142, x + 12, 166))
            lo, hi = patch.getextrema()
            if hi <= 80 or lo >= 180:
                return lo >= 180
            raise ValueError("信号不清，待复核")
        return [tuple(state(i * 250 + 55 + j * 70) for j in range(3)) for i in range(4)]


def check(folder: Path) -> bool:
    base, shot = [read_signal(folder / name) for name in ("reference.png", "picture.png")]
    def turns_on(frames):
        return not frames[0][1] and any(row[1] for row in frames[1:])
    if not all(map(turns_on, (base, shot))) or any(row[0] or row[2] for row in base):
        raise ValueError("未建立单一信号")
    return all(a[::2] == b[::2] for a, b in zip(base, shot))


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
