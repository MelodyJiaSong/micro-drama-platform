from pathlib import Path
import json
from PIL import Image


def same_pixels(left, right):
    """Only for a designated original, never for assessing similarity or style."""
    return (left.size == right.size and
            left.convert("RGBA").tobytes() == right.convert("RGBA").tobytes())


def check(folder: Path) -> bool:
    with Image.open(folder / "picture.png") as pair, Image.open(folder / "reference.png") as approved:
        if pair.width % 2 or pair.n_frames != 1 or approved.n_frames != 1:
            raise ValueError("需要两栏等宽的单帧图和一张定稿图")
        return same_pixels(pair.crop((pair.width // 2, 0, pair.width, pair.height)), approved)

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
