"""Scope and counterexamples for deterministic dialogue staging tests."""
from pathlib import Path
import runpy
import shutil

import pytest

PACKS = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_cases"


def checker(name):
    return runpy.run_path(str(PACKS / name / "run.py"))


@pytest.mark.parametrize("name", ["address-cue", "face-across-cut", "look-target", "pose-match"])
def test_pair_replays_from_own_directory(name):
    case = checker(name)
    for _ in range(2):
        assert case["check"](PACKS / name / "after") is True
        assert case["check"](PACKS / name / "before") is False


def test_same_instant_arm_pose_is_symmetric_and_independent_of_character():
    inspect = checker("pose-match")["inspect_text"]
    for actor in ("证人（W8）", "守门员（B2）"):
        for start in ("双臂交叉抱胸", "双手插在裤袋里"):
            for end in ("双臂交叉抱胸", "双手插在裤袋里"):
                text = f"同一瞬间切换机位，双臂全程可见。前镜末帧，{actor}{start}。后镜首帧，{actor}{end}。"
                assert inspect(text) == (start == end)
                assert inspect(text + "随后，该人物走向门口。") == (start == end)


@pytest.mark.parametrize("old,new", [
    ("同一瞬间", "隔天"), ("全程可见", "被门挡住"), ("后镜首帧", "后镜中段"),
    ("首帧，证人（W8）", "首帧，证人（W9）"), ("双臂交叉抱胸", "双臂垂在身侧"),
    ("后镜首帧", "中间已松开双臂。后镜首帧"), ("双手插在裤袋里", "松开双臂"),
])
def test_pose_match_abstains_when_incompatibility_is_not_proven(old, new):
    text = "同一瞬间切换机位，双臂全程可见。前镜末帧，证人（W8）双臂交叉抱胸。后镜首帧，证人（W8）双手插在裤袋里。"
    assert old in text
    with pytest.raises(ValueError, match="复核"):
        checker("pose-match")["inspect_text"](text.replace(old, new))


def test_address_needs_an_explicit_cue():
    check = checker("address-cue")["inspect_text"]
    phrase = "要求先转向嘉宾再开口。主持人在说“您呢”前，从观众转向嘉宾。"
    assert check(phrase)
    assert not check(phrase.replace("”前", "”后"))
    for other in (phrase.split("。", 1)[1], phrase.replace("观众", "嘉宾"),
                  phrase.replace("转向嘉宾再", "转向观众再"), "边走边叫住画外同事。"):
        with pytest.raises(ValueError):
            check(other)


def test_camera_must_be_distinct_from_listener():
    check = checker("look-target")["inspect_text"]
    text = "同一句话，视线不变，听者与镜头分开。双人镜头，记者看着队长。切近景，记者看着队长。"
    assert check(text)
    assert not check(text.replace("近景，记者看着队长", "近景，记者看着镜头"))
    for other in ("主观镜头。队长对着镜头回答。", text.replace("队长", "镜头"),
                  text.replace("近景，记者", "近景，教练"), text.replace("近景，记者看着队长", "近景，记者看着观众")):
        with pytest.raises(ValueError):
            check(other)


def test_ambiguous_and_changed_images_need_review(tmp_path):
    case = checker("face-across-cut")
    compare = case["compare"]
    assert compare(.25, .25)
    assert not compare(.31, -.08)
    for pair in ((.24, .33), (.31, .19), (.3, -.37)):
        with pytest.raises(ValueError):
            compare(*pair)
    folder = PACKS / "face-across-cut"
    shutil.copytree(folder / "after", tmp_path / "copy")
    shutil.copyfile(folder / "before/picture.png", tmp_path / "copy/picture.png")
    with pytest.raises(ValueError, match="画面变化"):
        case["check"](tmp_path / "copy")

