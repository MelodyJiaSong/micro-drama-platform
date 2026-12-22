from pathlib import Path
import json
import runpy

import pytest
from PIL import Image

PACKS = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_cases"


def checker(slug: str) -> dict:
    return runpy.run_path(str(PACKS / slug / "run.py"))


@pytest.mark.parametrize("name", ["target-side", "gesture-aim", "prop-description",
                                  "prop-chroma", "object-place", "fixed-aperture"])
def test_independent_polarities(name: str) -> None:
    folder = PACKS / name
    check = checker(name)["check"]
    assert check(folder / "after") is True
    assert check(folder / "before") is False


def test_target_can_be_on_either_side() -> None:
    check = checker("target-side")["inspect_text"]
    line = "固定机位，按画面左右。引导学生前往出口。出口在画面左侧。教师伸手指向画面左侧。"
    assert check(line)
    assert not check(line.replace("指向画面左侧", "指向画面右侧"))
    for outside in ("师傅侧身让路。", line.replace("固定机位", "反打机位"), line.replace("出口在", "入口在")):
        with pytest.raises(ValueError):
            check(outside)


def test_different_accessory_or_word_is_not_different_body() -> None:
    check = checker("prop-description")["inspect_text"]
    line = "连续两镜，同一件道具，物体本色不变。全景，箱子主体为褐色，系金绳。特写，箱子主体为棕色，系绿绳。"
    assert check(line)
    assert not check(line.replace("棕色", "绿色"))
    with pytest.raises(ValueError):
        check(line.replace("本色不变", "刚刚改色"))


def test_distinct_moments_do_not_prove_two_places_at_once() -> None:
    check = checker("object-place")["inspect_text"]
    line = "同步双机位，同一个物件，两处空间互不重叠。正面，卡片完全收在背包内。侧面，卡片完全收在双肩包内。"
    assert check(line)
    assert not check(line.replace("双肩包", "壁柜"))
    with pytest.raises(ValueError):
        check(line.replace("同步双机位", "隔天再看").replace("双肩包", "工具箱"))


def test_hand_projection_is_relative_to_a_visible_target() -> None:
    folder = PACKS / "gesture-aim/before"
    measure = checker("gesture-aim")["measure"]
    obj = json.loads((folder / "input.json").read_text(encoding="utf8"))["picture"]
    with Image.open(folder / "picture.png") as im:
        assert measure(im, dict(obj, target=[350, 396]))
        with pytest.raises(ValueError):
            measure(im, dict(obj, target=obj["elbow"]))


def test_ambiguous_color_or_exposure_requires_review() -> None:
    compare = checker("prop-chroma")["consistent"]
    assert compare(.50, .46)
    with pytest.raises(ValueError):
        compare(.51, .64)
    opening = checker("fixed-aperture")["opening"]
    with Image.new("RGB", (24, 12), "black") as image:
        with pytest.raises(ValueError):
            opening(image, dict(panel=[0, 0, 9, 12], gap=[10, 0, 20, 12]))

