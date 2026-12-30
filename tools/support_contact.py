"""检查已复核定位的接触点投影。只在同一持续倚靠、轮廓清楚且能排除前后错层时使用。"""
import hashlib
import json
from pathlib import Path
from PIL import Image


def clearance(width: int, support: list[int], point: int, error: int) -> int:
    """返回接触点到支撑物最近横向边界的有符号内距，单位为像素。"""
    left, right = support
    if not all(type(v) is int for v in (left, right, point, error)):
        raise ValueError("坐标须为整数像素")
    if not (0 < left < right < width - 1 and 0 < point < width - 1 and 0 < 2 * error < right - left):
        raise ValueError("支撑轮廓被裁切或定位误差过大")
    return min(point - left, right - point)


def observed(path: Path, marks: dict) -> bool:
    if hashlib.sha256(path.read_bytes()).hexdigest() != marks["sha256"]:
        raise ValueError("图像已变，重新定位")
    with Image.open(path) as im:
        y = marks["row"]
        if im.mode != "RGB" or im.n_frames != 1 or list(im.size) != marks["size"]:
            raise ValueError("画面格式或尺寸不符")
        if marks.get("visible") is not True or type(y) is not int or not 0 < y < im.height - 1:
            raise ValueError("遮挡或缺少可辨认的支撑轮廓")
        error = marks["error"]
        distance = clearance(im.width, marks["support"], marks["point"], error)
        if abs(distance) <= error:
            raise ValueError("落在定位误差内，需复核")
        return distance > 0


def check(folder: Path) -> bool:
    data = json.loads((folder / "input.json").read_text(encoding="utf8"))
    if data.get("continuous") is not True:
        raise ValueError("未约定持续倚靠或已移动，跳过")
    if not observed(folder / "reference.png", data["reference"]):
        raise ValueError("基准画面没有建立接触")
    return observed(folder / "picture.png", data["picture"])


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="内含 reference.png、picture.png 和 input.json 的复核目录")
    args = parser.parse_args()
    try:
        inside = check(args.folder)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(2, f"待复核，{exc}\n")
    if not inside:
        parser.exit(1, "阻断，接触点落在原支撑投影之外。\n")
    print("接触点在原支撑投影内。仍需核对支撑身份、纵深与实际接触。")


if __name__ == "__main__":
    main()
