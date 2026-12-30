"""The only drama input is the indexed and registered scene. Old files cannot override it."""
from pathlib import Path

import pytest

from tools import shot_pack


def test_legacy_pair_without_registry_cannot_be_a_source(tmp_path: Path):
    ep = tmp_path / "ai_videos/demo/episodes/ep01"
    ep.mkdir(parents=True)
    for leaf in ("filming.json", "prompts.json"):
        (ep / leaf).write_text('{"content": {"scenes": []}}')
    with pytest.raises((OSError, ValueError)):
        shot_pack.scene_input_packs(ep, False)
    assert not (ep / "_internal/seedance_audit.json").exists()
    assert not hasattr(shot_pack, "episode_problems")


def test_report_only_reads_registered_shot_and_never_writes_a_copy(tmp_path, monkeypatch):
    from tools import seedance_audit
    report = {"totals": dict(scenes=1, shots=1, passedShots=1, passedScenes=1),
              "scenes": {"ep02_s1": {"passed": True, "shots": {"st1": [{"status": "passed"}]}}}}
    monkeypatch.setattr(seedance_audit, "audit_episode", lambda ep: report)
    assert shot_pack.scene_input_packs(tmp_path, False, "ep02_s1_st1") == 0
    with pytest.raises(ValueError, match="productionKey"):
        shot_pack.scene_input_packs(tmp_path, False, "s1_st1")
    assert not list(tmp_path.iterdir())
