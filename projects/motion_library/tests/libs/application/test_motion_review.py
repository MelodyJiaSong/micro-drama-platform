import hashlib
import json
from pathlib import Path

import pytest

from libs.application.commands.motion__command import MotionCommand
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.domain.entities.catalog__entity import CatalogEntity
from libs.domain.value_objects.catalog__valueobject import pending_visual
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


def prepare(tmp_path, category="hand_strike"):
    reader = CatalogReader(tmp_path)
    writer = CatalogWriter(tmp_path)
    mapper = CatalogMapper()
    catalog = CatalogEntity()
    source = catalog.add_source({
        "schema_version": 1, "page_url": "https://example.org/a", "original_url": "https://example.org/a.mp4",
        "title": "A", "creator": "creator", "license": "CC0", "retrieved_at": "2026-11-30T00:00:00Z",
        "visual_review": pending_visual(),
    })[0]
    clip = catalog.add_clip({
        "schema_version": 1, "source_id": source["source_id"], "start_seconds": 0, "end_seconds": 1,
        "category": category, "tags": {}, "participant_count": 1, "status": "candidate",
        "visual_review": pending_visual(), "origin": "test", "phases": [],
    })
    writer.save(mapper.to_dao(catalog))
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    artifact = tmp_path / "motion.fbx"
    artifact.write_bytes(b"fbx")
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps([{
        "clip_id": clip["clip_id"], "model": "exmr", "workspace": str(workspace),
        "artifacts": {"fbx": str(artifact)},
        "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "1", "parameters": {}},
    }]), encoding="utf-8")
    return MotionCommand(reader, writer, mapper), reader, plan


def test_motion_registration_requires_real_workspace_and_artifacts(tmp_path):
    command, reader, plan = prepare(tmp_path)

    result = command.register(str(plan))

    assert result.errors == {}
    motion = reader.load().motions[0]
    assert motion["status"] == "raw"
    assert motion["qc"] == {"automatic": "not_run", "visual": "pending", "evidence": []}


def test_motion_review_hashes_real_reimport_and_dual_screen_evidence(tmp_path):
    command, reader, plan = prepare(tmp_path)
    motion_id = command.register(str(plan)).motion_ids[0]
    evidence = []
    for name, kind in (("reimport.json", "blender_reimport"), ("dual.json", "dual_screen_visual")):
        path = tmp_path / name
        path.write_bytes(name.encode())
        evidence.append({"type": kind, "path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    review = tmp_path / "review.json"
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pass",
        "reviewer": "independent", "reviewed_at": "2026-11-30T01:00:00Z", "evidence": evidence,
    }]), encoding="utf-8")

    result = command.review(str(review))

    assert result.errors == {}
    assert reader.load().motions[0]["status"] == "approved"


def test_pending_review_demotes_approved_motion_and_replaces_stale_evidence(tmp_path):
    command, reader, plan = prepare(tmp_path)
    motion_id = command.register(str(plan)).motion_ids[0]
    evidence = []
    for name, kind in (("reimport.json", "blender_reimport"), ("dual.json", "dual_screen_visual")):
        path = tmp_path / name
        path.write_bytes(name.encode())
        evidence.append({"type": kind, "path": str(path)})
    review = tmp_path / "review.json"
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pass",
        "reviewer": "independent", "reviewed_at": "2026-11-30T01:00:00Z", "evidence": evidence,
    }]), encoding="utf-8")
    assert command.review(str(review)).errors == {}
    for item in evidence:
        path = tmp_path / f"new_{Path(item['path']).name}"
        path.write_bytes(b"new")
        item["path"] = str(path)
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pending", "evidence": evidence,
    }]), encoding="utf-8")

    result = command.review(str(review))

    saved = reader.load().motions[0]
    assert result.errors == {}
    assert saved["status"] == "raw"
    assert saved["qc"]["visual"] == "pending"
    assert [item["path"] for item in saved["qc"]["evidence"]] == [item["path"] for item in evidence]
    assert "approval_fingerprint" not in saved["qc"]


def test_motion_review_rejects_missing_or_changed_evidence(tmp_path):
    command, reader, plan = prepare(tmp_path)
    motion_id = command.register(str(plan)).motion_ids[0]
    review = tmp_path / "review.json"
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pass",
        "reviewer": "independent", "reviewed_at": "2026-11-30T01:00:00Z",
        "evidence": [{"type": "dual_screen_visual", "path": str(tmp_path / "missing.json")}],
    }]), encoding="utf-8")

    result = command.review(str(review))

    assert result.errors
    assert reader.load().motions[0]["status"] == "raw"


@pytest.mark.parametrize("category", ["pair", "weapon"])
def test_pair_and_weapon_need_relationship_artifacts_before_approval(tmp_path, category):
    command, reader, plan = prepare(tmp_path, category)
    motion_id = command.register(str(plan)).motion_ids[0]
    evidence = []
    for name, kind in (("reimport.json", "blender_reimport"), ("dual.json", "dual_screen_visual")):
        path = tmp_path / name
        path.write_bytes(name.encode())
        evidence.append({"type": kind, "path": str(path)})
    review = tmp_path / "review.json"
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pass",
        "reviewer": "independent", "reviewed_at": "2026-11-30T01:00:00Z", "evidence": evidence,
    }]), encoding="utf-8")

    result = command.review(str(review))

    assert result.errors
    assert reader.load().motions[0]["status"] == "raw"



def test_incomplete_weapon_can_record_visual_pass_without_approval(tmp_path):
    command, reader, plan = prepare(tmp_path, "weapon")
    motion_id = command.register(str(plan)).motion_ids[0]
    evidence = []
    for name, kind in (("reimport.json", "blender_reimport"), ("dual.json", "dual_screen_visual")):
        path = tmp_path / name
        path.write_bytes(name.encode())
        evidence.append({"type": kind, "path": str(path)})
    review = tmp_path / "review.json"
    review.write_text(json.dumps([{
        "motion_id": motion_id, "automatic": "pass", "visual": "pass", "eligible": False,
        "reviewer": "independent", "reviewed_at": "2026-11-30T01:00:00Z", "evidence": evidence,
    }]), encoding="utf-8")

    result = command.review(str(review))

    saved = reader.load().motions[0]
    assert result.errors == {}
    assert saved["status"] == "raw"
    assert saved["qc"]["visual"] == "pass"
