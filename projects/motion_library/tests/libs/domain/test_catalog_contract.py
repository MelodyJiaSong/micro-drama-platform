import pytest

from libs.common.constants import CATEGORIES
from libs.domain.entities.catalog__entity import CatalogEntity
from libs.domain.errors.catalog__error import CatalogConflictError, CatalogValidationError
from libs.domain.value_objects.catalog__valueobject import pending_visual

SHA_A = "a" * 64
SHA_B = "b" * 64


def source(**changes):
    data = {
        "schema_version": 1,
        "page_url": "https://example.org/a",
        "original_url": "https://example.org/a.mp4",
        "title": "A",
        "creator": "A",
        "license": "CC0",
        "retrieved_at": "2026-11-29T00:00:00Z",
        "visual_review": pending_visual(),
    }
    data.update(changes)
    return data


def clip(source_id: str, **changes):
    data = {
        "schema_version": 1,
        "source_id": source_id,
        "start_seconds": 0,
        "end_seconds": 1,
        "category": "hand_strike",
        "tags": {},
        "participant_count": 1,
        "status": "planned",
        "visual_review": pending_visual(),
        "origin": "test",
        "phases": [],
    }
    data.update(changes)
    return data


def motion(clip_id: str, **changes):
    data = {
        "schema_version": 1,
        "clip_id": clip_id,
        "model": "exmr",
        "status": "raw",
        "workspace": "workspaces/clip_0001",
        "artifacts": {},
        "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "1", "parameters": {}},
        "qc": {"automatic": "pass", "visual": "pass", "evidence": []},
    }
    data.update(changes)
    return data


def catalog_with_motion(**motion_changes):
    catalog = CatalogEntity()
    saved_source = catalog.add_source(source())[0]
    saved_clip = catalog.add_clip(clip(saved_source["source_id"]))
    saved_motion = catalog.add_motion(motion(saved_clip["clip_id"], **motion_changes))
    return catalog, saved_motion


def test_ids_are_not_reused_after_removal_and_reordering():
    catalog = CatalogEntity()
    catalog.add_source(source())
    catalog.add_source(source(page_url="https://example.org/b", original_url="https://example.org/b.mp4"))
    catalog.add_source(source(page_url="https://example.org/c", original_url="https://example.org/c.mp4"))
    catalog.sources.pop(1)
    catalog.sources.reverse()

    added = catalog.add_source(source(page_url="https://example.org/d", original_url="https://example.org/d.mp4"))[0]

    assert added["source_id"] == "src_0004"
    assert [item["source_id"] for item in catalog.sources] == ["src_0003", "src_0001", "src_0004"]


@pytest.mark.parametrize("value", ["", "../src_0001", " src_0001", "src_0001 ", "clip_0001", 1])
def test_invalid_source_ids_are_rejected(value):
    with pytest.raises(CatalogValidationError):
        CatalogEntity(sources=[source(source_id=value)])


def test_all_nine_categories_are_accepted_without_changing_id_rules():
    catalog = CatalogEntity()
    saved_source = catalog.add_source(source())[0]
    for index, category in enumerate(CATEGORIES):
        saved = catalog.add_clip(clip(saved_source["source_id"], category=category, tags={"side": "left", "root": "in_place"}))
        assert saved["clip_id"] == f"clip_{index + 1:04d}"
        assert saved["category"] == category
        assert saved["tags"] == {"side": "left", "root": "in_place"}


def test_equivalent_page_and_original_urls_are_deduplicated():
    catalog = CatalogEntity()
    first = catalog.add_source(source())[0]
    equivalent = source(
        page_url="HTTPS://EXAMPLE.ORG:443/a",
        original_url="HTTPS://EXAMPLE.ORG:443/a.mp4",
    )

    assert catalog.add_source(equivalent) == (first, False)
    assert len(catalog.sources) == 1


def test_same_url_with_new_content_is_an_explicit_conflict():
    catalog = CatalogEntity()
    catalog.add_source(source(sha256=SHA_A))

    with pytest.raises(CatalogConflictError):
        catalog.add_source(source(sha256=SHA_B))


def test_content_sha_deduplicates_without_swallowing_different_content():
    catalog = CatalogEntity()
    first = catalog.add_source(source(sha256=SHA_A))[0]
    duplicate = source(
        page_url="https://example.org/b",
        original_url="https://example.org/b.mp4",
        sha256=SHA_A,
    )
    different = source(
        page_url="https://example.org/c",
        original_url="https://example.org/c.mp4",
        sha256=SHA_B,
    )

    assert catalog.add_source(duplicate) == (first, False)
    assert catalog.add_source(different)[0]["source_id"] == "src_0002"
    assert len(catalog.sources) == 2


def test_equivalent_sha_hex_case_is_deduplicated():
    catalog = CatalogEntity()
    first = catalog.add_source(source(sha256=SHA_A))[0]
    duplicate = source(
        page_url="https://example.org/b",
        original_url="https://example.org/b.mp4",
        sha256=SHA_A.upper(),
    )

    assert catalog.add_source(duplicate) == (first, False)


def test_invalid_sha_is_rejected_instead_of_participating_in_dedup():
    catalog = CatalogEntity()
    with pytest.raises(CatalogValidationError):
        catalog.add_source(source(sha256="not-a-sha"))


def test_clip_tags_must_be_an_object():
    catalog = CatalogEntity()
    saved_source = catalog.add_source(source())[0]
    with pytest.raises(CatalogValidationError):
        catalog.add_clip(clip(saved_source["source_id"], tags=[]))


def test_missing_source_id_is_a_named_validation_error():
    with pytest.raises(CatalogValidationError, match="source_id"):
        CatalogEntity(sources=[source()])


def test_boolean_is_not_accepted_as_schema_version():
    with pytest.raises(CatalogValidationError):
        CatalogEntity(sources=[source(source_id="src_0001", schema_version=True)])


@pytest.mark.parametrize(
    "record",
    [
        source(source_id="src_0001", technical={"unexpected": True}),
        source(source_id="src_0001", visual_review={**pending_visual(), "unexpected": True}),
    ],
)
def test_nested_source_unknown_keys_are_rejected(record):
    with pytest.raises(CatalogValidationError, match="unknown keys"):
        CatalogEntity(sources=[record])


@pytest.mark.parametrize("section", ["artifacts", "pipeline", "qc"])
def test_nested_motion_unknown_keys_are_rejected(section):
    catalog, saved_motion = catalog_with_motion()
    if section == "qc":
        saved_motion[section]["unexpected"] = True
    elif section == "pipeline":
        saved_motion[section] = {**saved_motion[section], "unexpected": True}
    else:
        saved_motion[section] = {"unexpected": True}
    with pytest.raises(CatalogValidationError, match="unknown keys"):
        catalog.validate()


def test_raw_to_approved_requires_and_retains_evidence():
    catalog, saved_motion = catalog_with_motion()
    with pytest.raises(CatalogValidationError):
        catalog.transition_motion(saved_motion["motion_id"], "approved", [])
    assert saved_motion["status"] == "raw"

    evidence = [
        {"type": "blender_reimport", "path": "reimport.json", "sha256": "a" * 64},
        {"type": "dual_screen_visual", "path": "dual-screen.json", "sha256": "b" * 64},
    ]
    catalog.transition_motion(saved_motion["motion_id"], "approved", evidence)
    assert saved_motion["status"] == "approved"
    assert saved_motion["qc"]["evidence"] == evidence


def test_loaded_approved_motion_cannot_bypass_evidence_gate():
    with pytest.raises(CatalogValidationError):
        catalog_with_motion(status="approved")


def test_changing_pipeline_after_approval_invalidates_current_approval():
    catalog, saved_motion = catalog_with_motion()
    catalog.transition_motion(saved_motion["motion_id"], "approved", [
        {"type": "blender_reimport", "path": "reimport.json", "sha256": "a" * 64},
        {"type": "dual_screen_visual", "path": "dual-screen.json", "sha256": "b" * 64},
    ])
    saved_motion["pipeline"]["parameters"]["seed"] = 2

    with pytest.raises(CatalogValidationError, match="stale|evidence"):
        catalog.validate()


def test_rejection_preserves_existing_evidence():
    catalog, saved_motion = catalog_with_motion()
    evidence = [
        {"type": "blender_reimport", "path": "reimport.json", "sha256": "a" * 64},
        {"type": "dual_screen_visual", "path": "dual-screen.json", "sha256": "b" * 64},
    ]
    catalog.transition_motion(saved_motion["motion_id"], "approved", evidence)

    rejection = {"type": "other", "path": "review-rejection.json", "sha256": "c" * 64}
    catalog.transition_motion(saved_motion["motion_id"], "rejected", [rejection])

    assert saved_motion["qc"]["evidence"] == evidence + [rejection]
    assert saved_motion["qc"]["visual"] == "pass"
