import json
from pathlib import Path

from libs.application.commands.clip__command import ClipCommand
from libs.application.commands.source__command import SourceCommand
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.domain.entities.catalog__entity import CatalogEntity
from libs.domain.value_objects.catalog__valueobject import pending_visual
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


class CountingWriter(CatalogWriter):
    def __init__(self, root: Path):
        super().__init__(root)
        self.write_count = 0
        self.save_count = 0

    def write_bytes(self, relative, data):
        self.write_count += 1
        return super().write_bytes(relative, data)

    def save(self, dao):
        self.save_count += 1
        return super().save(dao)


class CommonsStub:
    def __init__(self, pages):
        self.pages = pages
        self.contents = {info["original_url"]: content for info, content in pages.values()}
        self.fetch_count = 0
        self.download_count = 0

    def fetch(self, url):
        self.fetch_count += 1
        info, _ = self.pages[url]
        response = b"response:" + self.contents[info["original_url"]]
        return dict(info), response, "https://commons.example/query"

    def download(self, url, destination, headers=None):
        self.download_count += 1
        destination.write_bytes(self.contents[url])


class MediaStub:
    def __init__(self, fail_sources=()):
        self.fail_sources = set(fail_sources)
        self.probe_count = 0
        self.sheet_count = 0
        self.cut_calls = []

    def probe(self, source, output):
        self.probe_count += 1
        output.parent.mkdir(parents=True, exist_ok=True)
        technical = {
            "container": "mp4", "codec": "h264", "width": 640, "height": 360,
            "fps": "30/1", "duration": 5.0, "frames": 150,
        }
        output.write_text(json.dumps(technical), encoding="utf-8")
        return technical

    def contact_sheet(self, source, output, duration):
        self.sheet_count += 1
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(b"sheet")
        return [0.0, duration]

    def cut(self, source, output, start, end):
        self.cut_calls.append((source, output, start, end))
        if source.name in self.fail_sources:
            raise RuntimeError(f"injected cut failure: {source.name}")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(f"cut:{source.name}:{start}:{end}".encode())


def page(name):
    return {
        "page_url": f"https://example.org/wiki/File:{name}",
        "original_url": f"https://example.org/media/{name}.mp4",
        "title": name,
        "creator": "creator",
        "license": "CC0",
        "license_url": "https://example.org/license",
        "technical": {"duration": 5.0},
    }


def source_command(tmp_path, pages, media=None):
    reader = CatalogReader(tmp_path)
    writer = CountingWriter(tmp_path)
    commons = CommonsStub(pages)
    media = media or MediaStub()
    command = SourceCommand(reader, writer, CatalogMapper(), commons, media)
    return command, reader, writer, commons, media


def test_repeated_fetch_reuses_source_without_rewriting_or_reprobing(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, writer, commons, media = source_command(tmp_path, {url: (page("a"), b"same")})
    first = command.fetch([url])
    assert first.errors == {}
    before = (writer.write_count, writer.save_count, commons.download_count, media.probe_count, media.sheet_count)

    second = command.fetch([url])

    assert second.errors == {}
    assert second.source_ids == first.source_ids
    assert len(reader.load().sources) == 1
    assert (writer.write_count, writer.save_count, commons.download_count, media.probe_count, media.sheet_count) == before


def test_non_commons_source_preserves_html_response(tmp_path):
    url = "https://school.example.org/forms/8152.html"
    command, reader, _, _, _ = source_command(tmp_path, {url: (page("wudang"), b"same")})

    result = command.fetch([url])

    assert result.errors == {}
    assert reader.load().sources[0]["original_response_path"].endswith("src_0001.html")


def test_incomplete_existing_download_is_quarantined_and_retried(tmp_path):
    url = "https://commons.wikimedia.org/wiki/File:a"
    command, reader, _, commons, _ = source_command(tmp_path, {url: (page("a"), b"same")})
    original_fetch = commons.fetch
    def canonical_fetch(page_url):
        info, raw, request_url = original_fetch(page_url)
        return {**info, "page_url": page_url}, raw, request_url
    commons.fetch = canonical_fetch
    assert command.fetch([url]).errors == {}
    saved = reader.load().sources[0]
    Path(saved["original_response_path"]).write_text(json.dumps({
        "query": {"pages": [{"imageinfo": [{"size": 100}]}]},
    }))
    previous_downloads = commons.download_count

    result = command.fetch([url])

    assert result.errors == {}
    assert commons.download_count == previous_downloads + 1
    assert (tmp_path / "quarantine/sources/src_0001/incomplete.mp4").read_bytes() == b"same"
    assert (tmp_path / "quarantine/sources/src_0001/incomplete_contact_sheet.jpg").read_bytes() == b"sheet"
    assert Path(reader.load().sources[0]["media_path"]).read_bytes() == b"same"


def test_initial_fetch_keeps_visual_review_pending(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, _, _, _ = source_command(tmp_path, {url: (page("a"), b"same")})

    result = command.fetch([url])

    assert result.errors == {}
    review = reader.load().sources[0]["visual_review"]
    assert [review[key] for key in ("full_body", "occlusion", "stability")] == ["pending"] * 3
    assert review["reviewer"] is None
    assert review["evidence"] == []


def test_initial_fetch_persists_probe_and_contact_sheet_metadata(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, _, _, _ = source_command(tmp_path, {url: (page("a"), b"same")})

    result = command.fetch([url])

    assert result.errors == {}
    saved = reader.load().sources[0]
    assert saved["technical"]["width"] == 640
    assert saved["probe_path"].endswith("probe.json")
    assert saved["contact_sheet_path"].endswith("contact_sheet.jpg")
    assert Path(saved["probe_path"]).is_file()
    assert Path(saved["contact_sheet_path"]).is_file()


def test_different_urls_with_identical_download_bytes_merge_into_one_source(tmp_path):
    url_a = "https://example.org/wiki/File:a"
    url_b = "https://example.org/wiki/File:b"
    command, reader, _, _, _ = source_command(tmp_path, {url_a: (page("a"), b"same"), url_b: (page("b"), b"same")})

    result = command.fetch([url_a, url_b])

    assert result.errors == {}
    assert result.source_ids == ["src_0001"]
    assert len(reader.load().sources) == 1


def test_changed_content_conflict_preserves_original_response(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, _, commons, _ = source_command(tmp_path, {url: (page("a"), b"old")})
    assert command.fetch([url]).errors == {}
    saved = reader.load().sources[0]
    response_path = Path(saved["original_response_path"])
    original_response = response_path.read_bytes()
    Path(saved["media_path"]).unlink()
    commons.contents[saved["original_url"]] = b"new"

    result = command.fetch([url])

    assert result.errors
    assert response_path.read_bytes() == original_response
    assert reader.load().sources[0]["sha256"] == saved["sha256"]


def test_delete_source_removes_only_unused_owned_files(tmp_path):
    source_ids = save_reviewed_sources(tmp_path, count=2)
    source_id = source_ids[0]
    for relative in (f"sources/{source_id}/original.mp4", f"previews/{source_id}/contact_sheet.jpg", f"sources/metadata/{source_id}.json"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"owned")
    outside = tmp_path / "a.mp4"
    command, reader, _, _, _ = source_command(tmp_path, {})

    result = command.delete([source_id])

    assert result.errors == {}
    assert result.source_ids == [source_id]
    assert [item["source_id"] for item in reader.load().sources] == [source_ids[1]]
    assert not (tmp_path / "sources" / source_id).exists()
    assert not (tmp_path / "previews" / source_id).exists()
    assert not (tmp_path / "sources/metadata" / f"{source_id}.json").exists()
    assert outside.is_file()


def clip_command(tmp_path, media):
    return ClipCommand(CatalogReader(tmp_path), CatalogWriter(tmp_path), CatalogMapper(), media)


def save_reviewed_sources(tmp_path, count=1):
    reader = CatalogReader(tmp_path)
    writer = CatalogWriter(tmp_path)
    mapper = CatalogMapper()
    catalog = CatalogEntity()
    for index in range(count):
        name = chr(ord("a") + index)
        source = catalog.add_source({
            "schema_version": 1, **page(name), "retrieved_at": "2026-11-29T00:00:00Z",
            "visual_review": pending_visual(), "aliases": [],
        })[0]
        media_path = tmp_path / f"{name}.mp4"
        media_path.write_bytes(name.encode())
        catalog.update_source(
            source["source_id"], media_path=str(media_path), sha256="", bytes=1,
            technical={"duration": 5.0},
            visual_review={
                "full_body": "pass", "occlusion": "pass", "stability": "pass",
                "reviewer": "reviewer", "reviewed_at": "2026-11-29T01:00:00Z", "evidence": ["source-review.jpg"],
            },
        )
    writer.save(mapper.to_dao(catalog))
    return [item["source_id"] for item in catalog.sources]


def write_plans(tmp_path, source_ids, end=2.5):
    path = tmp_path / "plans.json"
    path.write_text(json.dumps([
        {
            "source_id": source_id, "start_seconds": 1.0, "end_seconds": end,
            "category": "hand_strike", "tags": {}, "participant_count": 1,
            "phases": ["prepare", "strike", "recover"],
        }
        for source_id in source_ids
    ]), encoding="utf-8")
    return path


def test_clip_cut_uses_requested_duration_and_stays_pending(tmp_path):
    source_ids = save_reviewed_sources(tmp_path)
    media = MediaStub()
    command = clip_command(tmp_path, media)

    result = command.create(str(write_plans(tmp_path, source_ids)))

    assert result.errors == {}
    assert len(result.clip_ids) == 1
    assert media.cut_calls[0][2:] == (1.0, 2.5)
    saved = CatalogReader(tmp_path).load().clips[0]
    assert saved["status"] == "pending_review"
    assert [saved["visual_review"][key] for key in ("full_body", "occlusion", "stability")] == ["pending"] * 3
    assert Path(saved["media_path"]).is_file()


def test_delete_clip_removes_owned_outputs_and_catalog_record(tmp_path):
    source_ids = save_reviewed_sources(tmp_path)
    command = clip_command(tmp_path, MediaStub())
    created = command.create(str(write_plans(tmp_path, source_ids)))
    clip_id = created.clip_ids[0]
    for relative in (f"previews/{clip_id}", f"workspaces/{clip_id}", f"exports/{clip_id}", f"qc/{clip_id}"):
        path = tmp_path / relative
        path.mkdir(parents=True)
        path.joinpath("artifact").write_bytes(b"owned")

    result = command.delete([clip_id])

    assert result.errors == {}
    assert result.clip_ids == [clip_id]
    assert CatalogReader(tmp_path).load().clips == []
    for relative in (f"clips/{clip_id}", f"previews/{clip_id}", f"workspaces/{clip_id}", f"exports/{clip_id}", f"qc/{clip_id}"):
        assert not (tmp_path / relative).exists()


def test_clip_cut_rejects_unreviewed_source_before_media_call(tmp_path):
    source_ids = save_reviewed_sources(tmp_path)
    reader = CatalogReader(tmp_path)
    writer = CatalogWriter(tmp_path)
    mapper = CatalogMapper()
    catalog = mapper.to_entity(reader.load())
    catalog.update_source(source_ids[0], visual_review=pending_visual())
    writer.save(mapper.to_dao(catalog))
    media = MediaStub()
    command = clip_command(tmp_path, media)

    result = command.create(str(write_plans(tmp_path, source_ids)))

    assert result.errors
    assert result.clip_ids == []
    assert media.cut_calls == []
    assert reader.load().clips == []


def test_clip_cut_rejects_end_beyond_source_duration_before_media_call(tmp_path):
    source_ids = save_reviewed_sources(tmp_path)
    media = MediaStub()
    command = clip_command(tmp_path, media)

    result = command.create(str(write_plans(tmp_path, source_ids, end=5.5)))

    assert result.errors
    assert result.clip_ids == []
    assert media.cut_calls == []
    assert CatalogReader(tmp_path).load().clips == []


def test_failed_cut_is_not_persisted_when_next_clip_succeeds(tmp_path):
    source_ids = save_reviewed_sources(tmp_path, count=2)
    media = MediaStub(fail_sources={"a.mp4"})
    command = clip_command(tmp_path, media)

    result = command.create(str(write_plans(tmp_path, source_ids)))

    assert len(result.errors) == 1
    assert len(result.clip_ids) == 1
    saved = CatalogReader(tmp_path).load().clips
    assert [item["clip_id"] for item in saved] == result.clip_ids
    assert all(item.get("media_path") for item in saved)


def test_incomplete_clip_visual_review_does_not_become_rejected(tmp_path):
    source_ids = save_reviewed_sources(tmp_path)
    command = clip_command(tmp_path, MediaStub())
    created = command.create(str(write_plans(tmp_path, source_ids)))
    review_path = tmp_path / "clip-review.json"
    review_path.write_text(json.dumps([{
        "clip_id": created.clip_ids[0], "full_body": "pending", "occlusion": "pass", "stability": "pass",
        "reviewer": "reviewer", "reviewed_at": "2026-11-29T02:00:00Z", "evidence": ["clip-review.jpg"],
    }]), encoding="utf-8")

    command.review(str(review_path))

    assert CatalogReader(tmp_path).load().clips[0]["status"] == "pending_review"


def test_merged_alias_reuses_complete_source_without_more_work(tmp_path):
    url_a = "https://example.org/wiki/File:a"
    url_b = "https://example.org/wiki/File:b"
    command, reader, writer, commons, media = source_command(tmp_path, {
        url_a: (page("a"), b"same"), url_b: (page("b"), b"same"),
    })
    assert command.fetch([url_a, url_b]).errors == {}
    before = (writer.write_count, writer.save_count, commons.download_count, media.probe_count, media.sheet_count)

    result = command.fetch([url_b])

    assert result.source_ids == ["src_0001"]
    assert result.errors == {}
    assert len(reader.load().sources[0]["aliases"]) == 1
    assert (writer.write_count, writer.save_count, commons.download_count, media.probe_count, media.sheet_count) == before


def test_merged_source_id_is_not_reused_for_new_source(tmp_path):
    urls = [f"https://example.org/wiki/File:{name}" for name in "abc"]
    command, reader, _, _, _ = source_command(tmp_path, {
        urls[0]: (page("a"), b"same"), urls[1]: (page("b"), b"same"), urls[2]: (page("c"), b"different"),
    })
    assert command.fetch(urls[:2]).errors == {}
    alias_response = Path(reader.load().sources[0]["aliases"][0]["original_response_path"])

    result = command.fetch([urls[2]])

    assert result.source_ids == ["src_0003"]
    assert alias_response.read_bytes() == b"response:same"


def test_complete_source_with_changed_media_is_a_conflict(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, _, _, _ = source_command(tmp_path, {url: (page("a"), b"same")})
    assert command.fetch([url]).errors == {}
    Path(reader.load().sources[0]["media_path"]).write_bytes(b"corrupt")

    result = command.fetch([url])

    assert "fingerprint mismatch" in result.errors[url]


def test_existing_source_recovers_missing_original_response(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, reader, _, commons, _ = source_command(tmp_path, {url: (page("a"), b"same")})
    assert command.fetch([url]).errors == {}
    response_path = Path(reader.load().sources[0]["original_response_path"])
    response_path.unlink()

    result = command.fetch([url])

    assert result.errors == {}
    assert commons.fetch_count == 2
    assert response_path.read_bytes() == b"response:same"


def test_reprobe_unchanged_media_does_not_rewrite_reviewed_contact_sheet(tmp_path):
    url = "https://example.org/wiki/File:a"
    command, _, _, _, media = source_command(tmp_path, {url: (page("a"), b"same")})
    assert command.fetch([url]).errors == {}
    before = media.sheet_count

    result = command.probe_all()

    assert result.errors == {}
    assert media.sheet_count == before


def test_failed_cut_id_is_not_reused_by_next_clip(tmp_path):
    source_ids = save_reviewed_sources(tmp_path, count=2)
    command = clip_command(tmp_path, MediaStub(fail_sources={"a.mp4"}))

    result = command.create(str(write_plans(tmp_path, source_ids)))

    assert result.clip_ids == ["clip_0002"]
    assert CatalogReader(tmp_path).load().clips[0]["source_id"] == source_ids[1]
