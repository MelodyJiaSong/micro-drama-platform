"""原稿自己交代的原因能否导致结尾，跟另一份稿子怎么写无关。"""
import hashlib
import json
from pathlib import Path
import runpy

import pytest


PACK = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_cases/accident-logic"
inspect_text = runpy.run_path(str(PACK / "run.py"))["inspect_text"]


def sample(side):
    source = PACK / side
    text = json.loads((source / "input.json").read_text("utf8"))["text"]
    evidence = json.loads((source / "evidence.json").read_text("utf8"))
    return text, evidence


def test_same_action_and_same_excuse_can_still_be_bad_writing():
    before, first = sample("before")
    after, second = sample("after")
    assert before.replace("10米", "2米") == after
    assert "立刻捏紧刹车" in after and "来不及了" in after
    for _ in range(2):
        no = inspect_text(before, first)
        yes = inspect_text(after, second)
        assert (no["margin_m"], no["collision_explained"]) == ("6", False)
        assert (yes["margin_m"], yes["collision_explained"]) == ("-2", True)


@pytest.mark.parametrize("gap,stop,expected", [
    ("150厘米", "2米", True), ("1.5m", "100cm", False), ("５米", "500公分", None),
    ("11米", "12米", True), ("2米", "1米", False),
])
def test_new_story_and_different_words_and_units(gap, stop, expected):
    lines = dict(fixed_path="矿车困在单轨上。", conditions=f"制动后要再跑{stop}。",
                 first_sight=f"转弯才见轨道上横着巨石，相距{gap}。",
                 immediate_braking="司机当即刹死。", collision="车头撞上石头。")
    text = "".join(lines.values())
    # Mark the exact interval within its own sentence, even for repeated digits.
    spans = {k: [text.index(v), text.index(v) + len(v)] for k, v in lines.items()}
    for name, parent, phrase in (("remaining_distance", "first_sight", gap),
                                 ("stopping_distance", "conditions", stop)):
        start = text.index(phrase, spans[parent][0])
        spans[name] = [start, start + len(phrase)]
    evidence = dict(sha256=hashlib.sha256(text.encode()).hexdigest(), spans=spans)
    assert inspect_text(text, evidence)["collision_explained"] is expected


def test_skip_when_the_premise_is_absent():
    assert inspect_text("他松开刹车，径直朝门撞去。", None) is None
    assert inspect_text("撞击声。黑屏。", None) is None


def test_never_use_old_annotations_after_a_rewrite_or_accept_a_verdict():
    text, marked = sample("before")
    with pytest.raises(ValueError):
        inspect_text(text.replace("10米", "2米"), marked)
    with pytest.raises(ValueError):
        inspect_text(text, {**marked, "correct": True})


@pytest.mark.parametrize("issue", ["missing", "outside", "partial", "overlap"])
def test_corrupt_evidence_is_a_data_error_not_a_pass(issue):
    text, marked = sample("before")
    spans = marked["spans"]
    if issue == "missing":
        del spans["immediate_braking"]
    elif issue == "outside":
        spans["remaining_distance"] = spans["stopping_distance"]
    elif issue == "partial":
        spans["remaining_distance"][0] += 1
    else:
        spans["collision"] = spans["fixed_path"]
    with pytest.raises(ValueError):
        inspect_text(text, marked)

