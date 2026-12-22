import pytest

from libs.domain.entities.catalog__entity import CatalogEntity
from libs.domain.errors.catalog__error import CatalogConflictError, CatalogValidationError
from libs.domain.value_objects.catalog__valueobject import pending_visual


def source(**changes):
    data = {"schema_version": 1, "page_url": "https://example.org/a", "original_url": "https://example.org/a.mp4", "title": "A", "creator": "A", "license": "CC0", "retrieved_at": "now", "visual_review": pending_visual()}
    data.update(changes)
    return data


def test_url_dedup_keeps_stable_id():
    catalog = CatalogEntity()
    first = catalog.add_source(source())
    second = catalog.add_source(source(title="Other"))
    assert first[1] is True
    assert second == (first[0], False)
    assert len(catalog.sources) == 1
    other = catalog.add_source(source(page_url="https://example.org/b", original_url="https://example.org/b.mp4"))
    assert other[0]["source_id"] == "src_0002"


def test_unknown_keys_are_rejected():
    catalog = CatalogEntity()
    with pytest.raises(CatalogValidationError, match="unknown keys"):
        catalog.add_source(source(unexpected=True))


def test_source_with_clips_cannot_be_removed():
    catalog = CatalogEntity()
    saved = catalog.add_source(source())[0]
    catalog.add_clip({"schema_version": 1, "source_id": saved["source_id"], "start_seconds": 0, "end_seconds": 1, "category": "hand_strike", "tags": {}, "participant_count": 1, "status": "planned", "visual_review": pending_visual(), "origin": "test", "phases": []})

    with pytest.raises(CatalogConflictError, match="cannot remove source with clips"):
        catalog.remove_source(saved["source_id"])

    assert len(catalog.sources) == 1


def test_visual_pending_by_default():
    review = pending_visual()
    assert [review[key] for key in ("full_body", "occlusion", "stability")] == ["pending"] * 3
    assert review["reviewer"] is None
    assert review["evidence"] == []


def test_invalid_interval_is_rejected():
    catalog = CatalogEntity()
    saved = catalog.add_source(source())[0]
    clip = {"schema_version": 1, "source_id": saved["source_id"], "start_seconds": 2, "end_seconds": 2, "category": "hand_strike", "tags": {}, "participant_count": 1, "status": "planned", "visual_review": pending_visual(), "origin": "test", "phases": []}
    with pytest.raises(CatalogValidationError, match="interval"):
        catalog.add_clip(clip)
