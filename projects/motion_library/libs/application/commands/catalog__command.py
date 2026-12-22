from pathlib import Path

from libs.application.dtos.catalog__dto import InitializeCdto
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.common.constants import ENGINE_ROOT
from libs.domain.value_objects.catalog__valueobject import pending_visual
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter

WENG_URL = "https://commons.wikimedia.org/wiki/File:Weng_Chun_Throw_Combinations.ogv"
BEIJING_URL = "https://commons.wikimedia.org/wiki/File:Beijing_Wushu_Team_-_2012_Tour.ogv"
EXISTING_RETRIEVED_AT = "2026-11-29T15:14:06.848172+00:00"
EXISTING_RESPONSE = Path(__file__).resolve().parents[3] / "assets" / "commons_existing_response.json"
EXISTING_METADATA = {
    WENG_URL: ("https://upload.wikimedia.org/wikipedia/commons/a/ae/Weng_Chun_Throw_Combinations.ogv?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=original", "https://creativecommons.org/licenses/by-sa/4.0"),
    BEIJING_URL: ("https://upload.wikimedia.org/wikipedia/commons/1/13/Beijing_Wushu_Team_-_2012_Tour.ogv?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=original", "https://creativecommons.org/licenses/by/3.0"),
}


class CatalogCommand:
    def __init__(self, data_root: Path, reader: CatalogReader, writer: CatalogWriter, mapper: CatalogMapper):
        self.data_root = data_root
        self.reader = reader
        self.writer = writer
        self.mapper = mapper

    def initialize(self) -> InitializeCdto:
        self.writer.initialize()
        catalog = self.mapper.to_entity(self.reader.load())
        changed = False
        if not catalog.motions:
            self._register_existing(catalog)
            changed = True
        changed = self._enrich_existing(catalog) or changed
        if changed:
            self.writer.save(self.mapper.to_dao(catalog))
        existing = [item["motion_id"] for item in catalog.motions if item["status"] == "candidate"]
        return InitializeCdto(str(self.data_root), existing)

    @staticmethod
    def _enrich_existing(catalog) -> bool:
        changed = False
        for source in catalog.sources:
            metadata = EXISTING_METADATA.get(source["page_url"])
            if not metadata:
                continue
            original_url, license_url = metadata
            values = {"original_url": original_url, "license_url": license_url, "retrieved_at": EXISTING_RETRIEVED_AT, "original_response_path": str(EXISTING_RESPONSE)}
            for key, value in values.items():
                if not source.get(key):
                    source[key] = value
                    changed = True
        return changed

    def _register_existing(self, catalog) -> None:
        attribution = ENGINE_ROOT / "outputs" / "wuxia_mocap" / "SOURCES.txt"
        weng = self._source(catalog, "weng_chun_throw.ogv", WENG_URL, "Weng Chun Throw Combinations.ogv", "Docktor No", "CC BY-SA 4.0", attribution)
        beijing = self._source(catalog, "beijing_wushu.ogv", BEIJING_URL, "Beijing Wushu Team - 2012 Tour.ogv", "Matthew Choi (Sinisark)", "CC BY 3.0", attribution)
        self._existing(catalog, weng, 0.0, 4.8, "pair", "wuxia_demo_weng_chun", "weng_chun", 2)
        self._existing(catalog, beijing, 20.0, 23.8, "pair", "wuxia_demo_unarmed", "unarmed", 2)
        self._existing(catalog, beijing, 23.7, 26.8, "weapon", "wuxia_demo_weapons", "weapons", 2)

    def _source(self, catalog, filename: str, url: str, title: str, creator: str, license_name: str, attribution: Path):
        media = ENGINE_ROOT / "downloads" / "source_videos" / filename
        original_url, license_url = EXISTING_METADATA[url]
        record = {
            "schema_version": 1, "page_url": url, "original_url": original_url, "title": title,
            "creator": creator, "license": license_name, "license_url": license_url,
            "retrieved_at": EXISTING_RETRIEVED_AT, "original_response_path": str(EXISTING_RESPONSE), "attribution_path": str(attribution),
            "media_path": str(media), "sha256": self.reader.sha256(media), "bytes": media.stat().st_size,
            "technical": {}, "visual_review": pending_visual(), "aliases": [],
        }
        return catalog.add_source(record)[0]

    def _existing(self, catalog, source: dict, start: float, end: float, category: str, workspace: str, output: str, people: int) -> None:
        clip = catalog.add_clip({
            "schema_version": 1, "source_id": source["source_id"], "start_seconds": start,
            "end_seconds": end, "category": category, "tags": {"origin": "existing_trial"},
            "participant_count": people, "status": "candidate", "visual_review": pending_visual(),
            "origin": "existing_trial", "phases": [],
        })
        root = ENGINE_ROOT / "outputs" / "wuxia_mocap"
        catalog.add_motion({
            "schema_version": 1, "clip_id": clip["clip_id"], "model": "exmr", "status": "candidate",
            "workspace": str(ENGINE_ROOT / "projects" / workspace),
            "artifacts": {"fbx": str(root / "fbx" / output), "blend": str(root / "blender" / output), "preview": str(root / f"{output}_preview.mp4")},
            "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "existing", "parameters": {}},
            "qc": {"automatic": "not_run", "visual": "pending", "evidence": []},
        })
