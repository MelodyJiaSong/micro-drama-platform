import json

import pytest

from tools.build_qc_review import main


@pytest.mark.parametrize("has_sword,expected", [(True, True), (False, False)])
def test_weapon_eligibility_requires_prop_and_grip(tmp_path, monkeypatch, has_sword, expected):
    visual = tmp_path / "visual.json"
    visual.write_text(json.dumps({"reviewer": "independent", "reviewed_at": "2026-12-02T00:00:00Z", "results": [{"clip_id": "clip_0001", "visual": "pass", "reason": "checked"}]}), encoding="utf-8")
    catalog = tmp_path / "catalog/catalog.json"
    catalog.parent.mkdir()
    catalog.write_text(json.dumps({
        "clips": [{"clip_id": "clip_0001", "category": "weapon"}],
        "motions": [{"motion_id": "motion_0001", "clip_id": "clip_0001", "artifacts": {"props": "sword.json", "grips": "grip.json"} if has_sword else {}}],
    }), encoding="utf-8")
    qc = tmp_path / "qc/clip_0001"
    qc.mkdir(parents=True)
    (qc / "automatic.json").write_text('{"status":"pass"}', encoding="utf-8")
    preview = tmp_path / "previews/clip_0001"
    preview.mkdir(parents=True)
    (preview / "dual_screen.json").write_text("{}", encoding="utf-8")
    output = tmp_path / "review.json"
    monkeypatch.setattr("sys.argv", ["build_qc_review.py", str(visual), str(catalog), str(output)])

    main()

    assert json.loads(output.read_text(encoding="utf-8"))[0]["eligible"] is expected
