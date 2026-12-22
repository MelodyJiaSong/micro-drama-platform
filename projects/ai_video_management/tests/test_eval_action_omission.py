"""Regression boundaries for the one prompt contract, independent of any production."""
import json
from pathlib import Path
import runpy
import pytest

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "ai_videos/_internal/eval_cases/action-omission"
diagnose = runpy.run_path(str(PACK / "run.py"))["diagnose"]
lock = json.loads((PACK / "lock.json").read_text(encoding="utf8"))
start, bridge, end = (lock[k][0] for k in ("start", "bridge", "end"))


def test_missing_action_is_the_only_perturbation():
    before, after = [json.loads((PACK / s / "input.json").read_text(encoding="utf8"))["text"]
                     for s in ("before", "after")]
    assert after.replace(bridge + "。", "") == before
    assert diagnose(before, lock) == "omitted"
    assert diagnose(after, lock) == "retained"


@pytest.mark.parametrize("fragment", ["", "他来不及了。", "没见到" + bridge + "。",
                                      "送货员立刻捏闸。", "另一人捏闸，车轮在湿地上打滑。"])
def test_omitted_or_not_the_locked_action(fragment):
    text = f"表演：{start}。{fragment}{end}。\n声音：{bridge}。\n备注：{bridge}。"
    assert diagnose(text, lock) == "omitted"


def test_framing_and_shot_boundaries_free_but_order_matters():
    alternative = lock["bridge"][1]
    assert diagnose(f"表演：{start}。\n切近景\n表演：{alternative}。雨还在下。{end}。", lock) == "retained"
    assert diagnose(f"表演：{start}。{end}。{bridge}。", lock) == "misplaced-or-repeated"
    assert diagnose(f"表演：{start}。{bridge}。{bridge}。{end}。", lock) == "misplaced-or-repeated"
    assert diagnose(f"表演：{end}。{bridge}。{start}。", lock) == "order"
    assert diagnose(f"表演：{bridge}。{end}。", lock) == "anchors"


def test_non_chase_subject_and_deliberately_reversed_chronology():
    # The first item in this approved flashback is the outcome.
    flashback = dict(start=["台灯熄灭"], bridge=["回放中猫碰掉插头"], end=["回到亮灯的清晨"])
    assert diagnose("表演：台灯熄灭。回放中猫碰掉插头。回到亮灯的清晨。", flashback) == "retained"
    assert diagnose("表演：台灯熄灭。回到亮灯的清晨。", flashback) == "omitted"


def test_no_contract_no_implicit_rule():
    for t in ["表演：演员故意撞上软垫。", f"表演：{start}。{end}。", "表演：画外一响。镜头落在碎片上。"]:
        assert diagnose(t, None) is None
    with pytest.raises(ValueError):
        diagnose("表演：空车滑出。", {})
    with pytest.raises(ValueError):
        diagnose("", lock)
    with pytest.raises(ValueError):
        diagnose("表演：空车滑出。", {**lock, "bridge": lock["start"]})

