import json
from hashlib import sha256
from pathlib import Path

import pytest
from pydantic import ValidationError

from libs.application.dtos.rubric__dto import Rubric, Rating
from libs.domain.value_objects.rubric__valueobject import RubricValue
from tests.test_eval_suite import client, run, submit, review


ROOT = Path(__file__).resolve().parents[3]
SUITE = Path("specs/development/ai_video_management/_internal/eval_suite")
RULE = SUITE / "cases/st17_v1/rubric.json"


def rule():
    return json.loads((ROOT / RULE).read_text(encoding="utf8"))


def ratings(**changes):
    return [{"id": d["id"], "score": changes.get(d["id"], 2), "quote": "手臂", "reason": "证据"}
            for d in rule()["dimensions"]]


@pytest.mark.parametrize("changes,score,status", [
    ({}, 100, "pass"),
    ({"facts": 0, "location": 1}, 85, "pass"),
    ({"facts": 0, "location": 0}, 80, "partial"),
    ({"cause": 1}, 90, "partial"),
    ({"fingers": 0, "cause": 0}, 60, "partial"),
    ({"fingers": 0, "cause": 0, "facts": 1}, 55, "fail"),
    ({"fingers": "unknown"}, None, "inconclusive"),
    ({"facts": "unknown"}, None, "inconclusive"),
])
def test_boundaries(changes, score, status):
    result = RubricValue(rule()).grade("手臂", ratings(**changes))
    assert (result["score"], result["status"]) == (score, status)
    if changes.get("cause") == 1:
        assert result["critical_gate"] == "fail"


def test_definition_and_evidence():
    data = rule()
    data["dimensions"][0]["applicable"] = False
    assert RubricValue(data).grade("手臂", ratings(facts="na"))["score"] == 100
    data["dimensions"][2]["applicable"] = False
    with pytest.raises(ValidationError):
        Rubric.model_validate(data)
    data = rule()
    data["dimensions"][0]["weight"] = 11
    with pytest.raises(ValidationError):
        Rubric.model_validate(data)
    with pytest.raises(ValidationError):
        Rating.model_validate(ratings(facts=True)[0])
    for rows in [ratings()[:-1], ratings()+ratings()[:1], ratings(facts=3), ratings(fingers="na"),
                 [{**r, "quote": "不存在"} for r in ratings()], [{**r, "quote": ""} for r in ratings()]]:
        with pytest.raises(ValueError):
            RubricValue(rule()).grade("手臂", rows)


def test_record_replay_compare_and_tamper(client, tmp_path):
    frame = tmp_path / rule()["frame"]
    frame.parent.mkdir(parents=True)
    frame.write_bytes(b"frame")
    data = rule()
    data["frame_sha256"] = sha256(frame.read_bytes()).hexdigest()
    (tmp_path / RULE).parent.mkdir(parents=True)
    (tmp_path / RULE).write_text(json.dumps(data), encoding="utf8")
    source = json.loads((ROOT / SUITE / "workspace.json").read_text(encoding="utf8"))
    w = client.get("/api/evals").json()["workspace"]
    w["datasets"] = [d for d in source["datasets"] if d["id"] == "st17_v1"]
    w["graders"] = [g for g in source["graders"] if g["id"] == "visual-detection"]
    w["targets"] = [{"id": name, "name": name, "version": name, "provider": "test", "model": "test",
                     "parameters": {"frame_sha256": data["frame_sha256"]}} for name in ["v1", "v2"]]
    from tests.test_eval_admission import register_fixture
    register_fixture(tmp_path, w)
    workspace = client.put("/api/evals/workspace", json=w).json()
    digest = client.get("/api/evals/rubrics/st17_v1").json()["sha256"]
    urls = []
    for target, score in [("v1", 0), ("v2", 2)]:
        record = run(client, workspace, dataset_id="st17_v1", target_id=target, split="regression")
        record = submit(client, record, "手臂", artifacts=[data["frame"]])
        record = review(client, record, "visual-detection", 0)
        url = "/api/evals/runs/" + record["id"]
        urls.append(url)
        body = dict(revision=record["revision"], trial_id=record["trials"][0]["id"], reviewer="test",
                    definition_sha256=digest, output_sha256=sha256("手臂".encode()).hexdigest(),
                    ratings=ratings(cause=score))
        for mismatch in ({"output_sha256": "0"*64}, {"definition_sha256": "0"*64}, {"revision": 1}):
            assert client.post(url + "/rubrics", json={**body, **mismatch}).status_code == 400
        response = client.post(url + "/rubrics", json=body)
        assert response.status_code == 200, response.text
        result = client.get(url).json()
        assert result["report"]["gate"] == "inconclusive"
        assert result["run"] == record
        assert result["rubric"]["records"][0]["result"]["score"] == 80 + 10 * score
    comparison_url = urls[1] + "?baseline=" + urls[0].split("/")[-1]
    comparison = client.get(comparison_url).json()["rubric"]["comparison"]
    assert comparison["comparable"] and comparison["before"] == 80 and comparison["after"] == 100
    data["version"] = "2"
    (tmp_path / RULE).write_text(json.dumps(data), encoding="utf8")
    body["definition_sha256"] = client.get("/api/evals/rubrics/st17_v1").json()["sha256"]
    assert client.post(url + "/rubrics", json=body).status_code == 200
    updated = client.get(comparison_url).json()["rubric"]
    assert len(updated["records"]) == 2 and not updated["comparison"]["comparable"]
    record_path = next((tmp_path / ".audit/eval_suite/runs" / record["id"] / "rubrics").glob("*.json"))
    record_path.write_text("{}", encoding="utf8")
    assert client.get(url).json()["rubric"]["status"] == "invalid"
    frame.write_bytes(b"replacement")
    assert client.get(urls[0]).json()["rubric"]["status"] == "invalid"
