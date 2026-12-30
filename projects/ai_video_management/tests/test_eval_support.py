import runpy
from pathlib import Path
import pytest

CASE = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_cases/support-contact"
RULE = runpy.run_path(str(CASE / "run.py"))


def test_support_across_cut():
    for side in ["after", "before"]:
        assert RULE["check"](CASE / side) is (side == "after")


def test_move_camera_or_change_scale():
    gap = RULE["clearance"]
    assert gap(900, [120, 210], 170, 5) > 5
    assert gap(900, [480, 660], 560, 10) > 10
    assert gap(900, [480, 660], 400, 10) < -10
    assert gap(900, [480, 660], 690, 10) < -10
    with pytest.raises(ValueError):
        gap(900, [0, 660], 560, 10)


def test_do_not_score_missing_or_ambiguous_evidence(tmp_path):
    import json
    import shutil
    dest = tmp_path / "sample"
    shutil.copytree(CASE / "after", dest)
    path = dest / "input.json"
    data = json.loads(path.read_text(encoding="utf8"))
    for change in ({"visible": False}, {"point": data["picture"]["support"][0]}, {"sha256": "x"}):
        path.write_text(json.dumps({**data, "picture": {**data["picture"], **change}}), encoding="utf8")
        with pytest.raises(ValueError):
            RULE["check"](dest)
    path.write_text(json.dumps({**data, "continuous": False}), encoding="utf8")
    with pytest.raises(ValueError):
        RULE["check"](dest)

@pytest.mark.parametrize("distance,allowed", [(-9, False), (-8, None), (8, None), (9, True)])
def test_observation_band(distance, allowed):
    import json
    folder = CASE / "after"
    m = json.loads((folder / "input.json").read_text(encoding="utf8"))["picture"]
    m["point"] = m["support"][0] + distance
    if allowed is None:
        with pytest.raises(ValueError):
            RULE["observed"](folder / "picture.png", m)
    else:
        assert RULE["observed"](folder / "picture.png", m) is allowed


def test_invalid_reference_is_never_a_hit(tmp_path):
    import json
    import shutil
    folder = tmp_path / "test"
    shutil.copytree(CASE / "before", folder)
    path = folder / "input.json"
    data = json.loads(path.read_text(encoding="utf8"))
    data["reference"]["point"] = 200
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="基准"):
        RULE["check"](folder)
