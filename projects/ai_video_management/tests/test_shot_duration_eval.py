import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

from libs.domain.value_objects.shot_duration__valueobject import ShotDuration

PACK = Path(__file__).resolve().parents[3] / "ai_videos/_internal/eval_labs/shot-duration"
RUN = runpy.run_path(str(PACK / "run.py"))


def cases():
    return json.loads((PACK / "cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("value,expected", [
    ("0.02", "pass"), ("1e-4", "pass"), ("-0", "fail"), ("null", "fail"),
    ("true", "fail"), ("false", "fail"), ('"3"', "fail"), ("[]", "fail"),
    ("NaN", "inconclusive"), ("Infinity", "inconclusive"),
])
def test_json_seconds(value, expected):
    plan = '{"shots":[{"duration":' + value + '}]}'
    assert ShotDuration.decide(plan)[0] == expected


def test_locates_every_invalid_shot():
    verdict, evidence = ShotDuration.decide('{"shots":[{"duration":1},null,{"duration":-2}]}')
    assert verdict == "fail"
    assert "shots[1].duration" in evidence and "shots[2].duration" in evidence
    assert "shots[0]" not in evidence


@pytest.mark.parametrize("only", ["duration", "structure", "all"])
def test_replays_each_check_independently(only):
    report = RUN["replay"](RUN["graders"](only), cases())
    assert report["status"] == "pass"
    assert len(report["rows"]) == 11
    keys = {"structure", "duration"} if only == "all" else {only}
    assert all(row["actual"]["checks"].keys() == keys for row in report["rows"])


def test_frozen_oracle_and_control_failure():
    changed = cases()
    changed["regression"][1]["duration"] = "pass"
    assert RUN["replay"](RUN["graders"]("duration"), changed)["status"] == "invalid"
    report = RUN["replay"]({"duration": lambda _: ("pass", "")}, cases())
    assert report["status"] == "invalid"
    assert all(row["section"] == "controls" for row in report["rows"])


def test_calibration_passes_but_regression_catches_first_shot_only():
    def first_only(text):
        data = json.loads(text)
        if isinstance(data["shots"], list) and len(data["shots"]) > 1:
            data["shots"] = data["shots"][:1]
            text = json.dumps(data)
        return ShotDuration.decide(text)

    report = RUN["replay"]({"duration": first_only}, cases())
    assert report["status"] == "fail"
    assert [r["id"] for r in report["rows"] if r["mismatches"]] == ["第二镜为负"]


def test_cli_does_not_trade_off_a_regression(tmp_path):
    baseline = tmp_path / "old.json"
    candidate = tmp_path / "new.json"
    baseline.write_text('{"shots":[{"duration":2}]}', encoding="utf-8")
    command = [sys.executable, "-I", str(PACK / "run.py"), "--json",
               "--baseline", str(baseline), "--input", str(candidate)]
    for text, code, verdict, losses in [
        ('{"shots":[{"duration":0}],"duration":2}', 1, "fail", ["duration"]),
        ('{"shots":[],"duration":2}', 2, "inconclusive", ["duration"]),
        ('{"shots":[{"duration":2}],"duration":2}', 0, "pass", []),
    ]:
        candidate.write_text(text, encoding="utf-8")
        run = subprocess.run(command, capture_output=True, cwd=tmp_path)
        assert run.returncode == code, run.stderr
        report = json.loads(run.stdout)
        assert report["self_check"]["status"] == "pass"
        assert report["status"] == verdict and report["regressions"] == losses
        assert report["baseline"]["checks"]["structure"]["verdict"] == "fail"
