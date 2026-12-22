import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


import hashlib
from PIL import Image, ImageStat


def pixels(folder, name, contract):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != contract["sha256"]:
        raise ValueError("标注与图像不符，请重新定位")
    image = Image.open(path)
    if image.mode != "RGB" or image.n_frames != 1 or list(image.size) != contract["size"]:
        raise ValueError("输入不是约定的单张原图")
    return image


def region(image, box):
    a, b, x, y = box
    if not (0 <= a < x <= image.width and 0 <= b < y <= image.height):
        raise ValueError("定位区域超出画面")
    return image.crop(box)


def tone(image, marks):
    red, green, blue = ImageStat.Stat(region(image, marks["body"])).median
    if min(red, green, blue) < 15 or max(red, green, blue) > 241:
        raise ValueError("阴影或过曝，无法比色")
    return green / red


def consistent(a, b):
    gap = abs(a - b)
    if gap <= .07:
        return True
    if gap >= .18:
        return False
    raise ValueError("落入不确定区间，需复看光照")


def check(folder):
    info = read(folder / "input.json")
    return consistent(*(tone(pixels(folder, k + ".png", info[k]), info[k])
                        for k in ("reference", "picture")))


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
