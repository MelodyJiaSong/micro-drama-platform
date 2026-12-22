import pytest

from libs.domain.entities.catalog__entity import CatalogEntity
from libs.domain.errors.catalog__error import CatalogValidationError
from libs.domain.value_objects.catalog__valueobject import pending_visual
from libs.infrastructure.daos.catalog__dao import CatalogDao
from libs.infrastructure.errors.catalog__error import CatalogWriteValidationError
from libs.infrastructure.writers.catalog__writer import CatalogWriter


def source(**changes):
    record = {
        "schema_version": 1, "source_id": "src_0001",
        "page_url": "https://example.org/a", "original_url": "https://example.org/a.mp4",
        "title": "A", "creator": "creator", "license": "CC0",
        "retrieved_at": "2026-11-29T00:00:00Z", "visual_review": pending_visual(),
    }
    record.update(changes)
    return record


@pytest.mark.parametrize("field,value", [("page_url", 1), ("title", 1), ("retrieved_at", None)])
def test_source_required_string_fields_reject_wrong_types(field, value):
    with pytest.raises(CatalogValidationError):
        CatalogEntity(sources=[source(**{field: value})])


def test_source_visual_evidence_must_be_an_array():
    review = {**pending_visual(), "evidence": "not-an-array"}
    with pytest.raises(CatalogValidationError):
        CatalogEntity(sources=[source(visual_review=review)])


def test_writer_rejects_wrong_nested_technical_field_type(tmp_path):
    record = source(technical={"duration": "5.0"})
    with pytest.raises(CatalogWriteValidationError):
        CatalogWriter(tmp_path).save(CatalogDao(sources=[record]))


def test_preview_alone_cannot_approve_motion():
    catalog = CatalogEntity()
    saved_source = catalog.add_source(source())[0]
    saved_clip = catalog.add_clip({
        "schema_version": 1, "source_id": saved_source["source_id"],
        "start_seconds": 0, "end_seconds": 1, "category": "hand_strike", "tags": {},
        "participant_count": 1, "status": "planned", "visual_review": pending_visual(),
        "origin": "test", "phases": [],
    })
    saved_motion = catalog.add_motion({
        "schema_version": 1, "clip_id": saved_clip["clip_id"], "model": "exmr", "status": "raw",
        "workspace": "workspaces/clip_0001", "artifacts": {"preview": "preview.mp4"},
        "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "1", "parameters": {}},
        "qc": {"automatic": "pass", "visual": "pass", "evidence": []},
    })

    with pytest.raises(CatalogValidationError):
        catalog.transition_motion(saved_motion["motion_id"], "approved", ["preview.mp4"])
    assert saved_motion["status"] == "raw"
