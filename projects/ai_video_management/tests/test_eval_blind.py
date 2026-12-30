import base64
import json
from io import BytesIO
from pathlib import Path
import sys

import pytest
from PIL import Image, PngImagePlugin

from apps.case_admission_job import blind, images, probe
from libs.application.queries.rubric__query import RubricQuery
from libs.infrastructure.readers.case_admission__reader import SUITE, load_catalog, read_object
from libs.infrastructure.readers.rubric__reader import RubricReader

ROOT = Path(__file__).resolve().parents[3]
ROWS = {r["id"]: r for r in load_catalog(ROOT / SUITE / "admission.json")["cases"]}
PINS = read_object(ROOT / SUITE / "blind_inputs.json")
KEYS = {
    "TC-0004": {"image"}, "TC-0020": {"image", "use"},
    "TC-0006": {"permissions", "submitted"}, "TC-0007": {"review", "submitted"},
    "TC-0008": {"actual", "required", "declared"}, "TC-0012": {"groups", "order"},
    "TC-0037": {"text"},
    "TC-0038": {"text"}, "TC-0039": {"image"},
    "TC-0040": {"text"}, "TC-0041": {"image", "reference"},
    "TC-0042": {"text"}, "TC-0043": {"image", "reference"},
    "TC-0047": {"text"},
    "TC-0048": {"text"},
    "TC-0049": {"text"},
    "TC-0050": {"text"},
    "TC-0051": {"text"},
    "TC-0053": {"image", "reference"},
    "TC-0054": {"image", "reference"},
    "TC-0055": {"text"},
    "TC-0056": {"text"},
    "TC-0057": {"image", "reference"},
    "TC-0058": {"text"},
    "TC-0059": {"text"},
    "TC-0060": {"image", "reference"},
    "TC-0061": {"text"},
    "TC-0062": {"image", "reference"},
    "TC-0063": {"image", "reference"},
    "TC-0064": {"image", "reference"},
    "TC-0065": {"image", "reference"},
    "TC-0066": {"image", "reference"},
    "TC-0067": {"image", "reference"},
    "TC-0068": {"image", "reference"},
    "TC-0069": {"text"},
    "TC-0070": {"text"},
    "TC-0071": {"text"},
    "TC-0072": {"text"},
    "TC-0052": {"image", "reference"},
    "TC-0044": {"text"}, "TC-0045": {"image", "reference"}, "TC-0046": {"text"},
}


@pytest.mark.parametrize("case", sorted(PINS))
def test_visible_input_is_exactly_one_reviewed_sample(case):
    row = dict(ROWS[case], expectation="secret-answer", prompt="secret-prompt", reference="secret-path")
    pair = dict(blind.packets(ROOT, row))
    assert set(pair) == {"before", "after"}
    assert pair["before"] != pair["after"]
    for payload in pair.values():
        body = json.loads(payload)
        assert body.keys() == KEYS[case]
        for key in ("image", "reference"):
            if key not in body:
                continue
            image = Image.open(BytesIO(base64.b64decode(body.pop(key), validate=True)))
            assert image.mode == "RGB" and not image.info
        raw = json.dumps(body, ensure_ascii=False)
        for hidden in ["TC-", "before", "after", "negative", "positive", "secret-", "threshold",
                       "ai_videos", "ep1_", "grader", "sha256", "prompt", "rubric"]:
            assert hidden not in raw
    if case == "TC-0037":
        assert "10米" in json.loads(pair["before"])["text"]
        assert "10米" not in json.loads(pair["after"])["text"]


def test_projection_strips_image_comments_and_keeps_pixels():
    image = Image.new("RGB", (4, 2), "blue")
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("comment", "secret-answer")
    stream = BytesIO()
    image.save(stream, format="PNG", pnginfo=metadata)
    raw = base64.b64decode(blind._image(stream.getvalue()))
    assert b"secret-answer" not in raw
    assert Image.open(BytesIO(raw)).tobytes() == image.tobytes()


@pytest.mark.parametrize("case", sorted(set(ROWS) - set(PINS)))
def test_no_unapproved_delivery(case):
    with pytest.raises(blind.Blocked):
        blind.packets(ROOT, ROWS[case])


def test_changed_payload_or_case_is_not_authorized(monkeypatch):
    row = ROWS["TC-0037"]
    with pytest.raises(blind.Blocked):
        blind.packets(ROOT, dict(row, seal="stale"))
    project = blind.project
    monkeypatch.setattr(blind, "project", lambda *args: {**project(*args), "leak": "answer"})
    with pytest.raises(blind.Blocked, match="输入不符"):
        blind.packets(ROOT, row)


def test_unverified_environment_cannot_dispatch(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["run", "--case", "TC-0020"])
    monkeypatch.setattr(blind, "preflight", lambda *args: {"TC-0020": {"input": "ready"}})
    for main in (images.main, blind.main):
        with pytest.raises(SystemExit) as err:
            main()
        assert err.value.code != 0
    assert "禁止" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="共享目录派发已关闭"):
        probe.prepare()


def test_management_report_cannot_self_certify(monkeypatch):
    query = RubricQuery(RubricReader(ROOT))
    from types import SimpleNamespace
    forged = {"blind_evaluation": {"status": "pass"}, "run": {"target": {"id": "agent"},
              "trials": [{"trace": '{"isolated":true}'}]}}
    monkeypatch.setattr(query.suite, "run", lambda *args: SimpleNamespace(payload=forged))
    monkeypatch.setattr(query, "records", lambda *args: {})
    monkeypatch.setattr(query, "measurement_results", lambda *args: [])
    monkeypatch.setattr(query, "validation_score", lambda *args: {"status": "pass"})
    assert query.run("example").payload["blind_evaluation"]["status"] == "inconclusive"
