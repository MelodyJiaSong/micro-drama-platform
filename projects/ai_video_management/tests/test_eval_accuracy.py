"""让读者看到的样本数据与冻结输入、脚本实际读取的字段一致。"""
from hashlib import sha256
from pathlib import Path

import pytest
from PIL import Image, ImageStat

from libs.domain.value_objects.atomic_measurement__valueobject import measure
from libs.infrastructure.readers.case_admission__reader import PACKS, SUITE, read_object

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / PACKS
BRIEFS = read_object(ROOT / SUITE / "presentation.json")
CASES = read_object(ROOT / SUITE / "admission.json")["cases"]


def test_visible_prompts_are_verbatim():
    for case in CASES:
        folder = DATA / case["dataset"]
        if not (folder / "before/input.json").is_file():
            continue
        snapshot = read_object(folder / "case.json")
        for side in ("before", "after"):
            prompt = snapshot[side].get("prompt")
            if prompt:
                assert prompt == read_object(folder / side / "input.json")["text"], (folder, side)


def test_material_label_is_quoted_from_the_displayed_frame():
    video = read_object(DATA / "no_material_labels_v1/case.json")
    first, = [a for a in video["negative_anchors"] if a["frame"] == video["comparison"]["frame"]]
    assert first["text"] in BRIEFS["TC-0002"]["wrong"]
    assert f'第 {first["timestamp"]} 秒' in BRIEFS["TC-0002"]["wrong"]


def test_renamed_thumbnail_is_actually_a_duplicate():
    folder = DATA / "board-disguise"
    name = "extra/costume.webp"
    assert (folder / "before/pack" / name).read_bytes() == (folder / "before/review/player.webp").read_bytes()
    assert name in BRIEFS["TC-0007"]["wrong"]
    assert [p.name for p in (folder / "after/pack").rglob("*") if p.is_file()] == ["portrait.jpg"]


@pytest.mark.parametrize("side,example", [("after", "correct"), ("before", "wrong")])
def test_file_counts_are_per_directory(side, example):
    folder = DATA / "pack-files" / side
    refs = read_object(folder / "input.json")["refs"]
    declared = {"manifest.json", "prompt.txt"} | {r[k] for r in refs for k in ("file", "upload")}
    actual = {p.relative_to(folder / "pack").as_posix() for p in (folder / "pack").rglob("*") if p.is_file()}
    text = BRIEFS["TC-0008"][example]
    assert f"{len(refs)} 份参考" in text
    if example == "wrong":
        extra, = actual - declared
        assert not declared - actual and extra in text
        assert f"登记 {len(declared)} 个文件，实有 {len(actual)} 个" in text
    else:
        assert declared == actual and f"各 {len(actual)} 个" in text
        assert all(sha256((folder / "pack" / r["file"]).read_bytes()).hexdigest() == r["sha256"] for r in refs)


def test_group_summary_matches_order_and_durations():
    folder = DATA / "take-order"
    good = read_object(folder / "after/input.json")
    bad = read_object(folder / "before/input.json")
    groups = good["groups"]
    assert [shot for group in groups for shot in group["shots"]] == good["order"] == bad["order"]
    assert bad["groups"] == []
    assert all(0 < g["duration"] <= 30 for g in groups)
    assert f'{len(groups)} 段按顺序覆盖 {len(good["order"])} 项' in BRIEFS["TC-0012"]["correct"]
    assert f'最长一段 {max(g["duration"] for g in groups)} 秒' in BRIEFS["TC-0012"]["correct"]
    assert f'{len(bad["order"])} 项' in BRIEFS["TC-0012"]["wrong"]


def test_baselines_and_deltas_come_from_each_sides_pixels():
    folder = DATA / "set-match"
    def patch(path):
        with Image.open(path) as frame:
            return ImageStat.Stat(frame.convert("RGB").crop((8, 8, 64, 48))).mean

    assert (folder / "after/reference.png").read_bytes() == (folder / "before/reference.png").read_bytes()
    for side in ("after", "before"):
        base = patch(folder / side / "reference.png")
        actual = patch(folder / side / "picture.png")
        delta = [abs(a - b) for a, b in zip(base, actual)]
        if side == "after":
            assert max(delta) == 0
        else:
            assert max(delta) == delta[0] > 6
            assert f"红色通道相差约 {delta[0]:.2f}" in BRIEFS["TC-0023"]["wrong"]


def test_plan_measurement_examples_match_both_displayed_objects():
    profile = read_object(ROOT / SUITE / "measurements.json")["plan-shape"]
    examples = read_object(ROOT / SUITE / "measurement_examples.json")["plan-shape"]
    for i, shots in enumerate(("null", "[]")):
        record = measure("TC-0027", profile, {"output": '{"shots":' + shots + ',"duration":0}'})
        assert {f["predicate"]: f["value"] for f in record["observations"]["structural"]} == {
            key: values[i] for key, values in examples.items()
        }
