"""Scope and counterexamples for deterministic dialogue staging tests."""
from pathlib import Path
import runpy
import shutil

import pytest

PACKS = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_cases"


def checker(name):
    return runpy.run_path(str(PACKS / name / "run.py"))


@pytest.mark.parametrize("name", ["address-cue", "face-across-cut", "look-target"])
def test_pair_replays_from_own_directory(name):
    case = checker(name)
    for _ in range(2):
        assert case["check"](PACKS / name / "after") is True
        assert case["check"](PACKS / name / "before") is False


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

