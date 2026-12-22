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


def measure(image, marks):
    patch = region(image, marks["palm"])
    skin = [(x, y) for x in range(patch.width) for y in range(patch.height)
            if 90 <= (rgb := patch.getpixel((x, y)))[0] and rgb[0] > rgb[1] > rgb[2] and rgb[0] - rgb[2] > 32]
    if len(skin) < patch.width * patch.height * .24:
        raise ValueError("掌心不清")
    palm_x = marks["palm"][0] + sum(x for x, _ in skin) / len(skin)
    origin = marks["elbow"][0]
    target = marks["target"][0]
    for x, y in (marks["elbow"], marks["target"]):
        if not (0 <= x < image.width and 0 <= y < image.height):
            raise ValueError("手肘或目标超界")
    if min(abs(palm_x - origin), abs(target - origin)) < image.width * .045:
        raise ValueError("横向分量不足，无法区分前后和左右")
    return (palm_x - origin) * (target - origin) > 0


def check(folder):
    info = read(folder / "input.json")["picture"]
    return measure(pixels(folder, "picture.png", info), info)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
