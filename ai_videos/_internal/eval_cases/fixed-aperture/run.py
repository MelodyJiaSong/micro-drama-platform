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


def opening(image, marks):
    def light(key):
        return ImageStat.Stat(region(image, marks[key]).convert("L")).mean[0]
    control = light("panel")
    if not 95 <= control <= 210:
        raise ValueError("不能确认曝光或定位")
    ratio = light("gap") / control
    if ratio <= .46:
        return True
    if ratio >= .78:
        return False
    raise ValueError("开口区看不清，不能判定开合")


def check(folder):
    info = read(folder / "input.json")
    state = [opening(pixels(folder, k + ".png", info[k]), info[k])
             for k in ("reference", "picture")]
    return state[0] == state[1]


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
