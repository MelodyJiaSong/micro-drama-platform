from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import time
import urllib.parse

from libs.application.dtos.source__dto import SourceFetchCdto
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.domain.errors.catalog__error import CatalogConflictError
from libs.infrastructure.clients.commons__client import CommonsClient
from libs.infrastructure.clients.media__client import MediaClient
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


class SourceCommand:
    def __init__(self, reader: CatalogReader, writer: CatalogWriter, mapper: CatalogMapper, commons: CommonsClient, media: MediaClient):
        self.reader = reader
        self.writer = writer
        self.mapper = mapper
        self.commons = commons
        self.media = media

    def fetch_pilot(self) -> SourceFetchCdto:
        path = Path(__file__).resolve().parents[3] / "assets" / "pilot_sources.json"
        return self.fetch(self.reader.read_json(path))

    def fetch(self, urls: list[str]) -> SourceFetchCdto:
        result = SourceFetchCdto()
        for url in urls:
            try:
                source_id = self._fetch_one(url)
                if source_id not in result.source_ids:
                    result.source_ids.append(source_id)
            except Exception as error:
                result.errors[url] = str(error)
        return result

    def _fetch_one(self, url: str) -> str:
        catalog = self.mapper.to_entity(self.reader.load())
        existing = catalog.find_source(page_url=url)
        if existing and self._complete(existing):
            return existing["source_id"]
        if existing:
            if not existing.get("original_response_path") or not Path(existing["original_response_path"]).is_file():
                info, raw, _ = self.commons.fetch(url)
                if existing["original_url"] and info["original_url"] != existing["original_url"]:
                    raise CatalogConflictError(f"source URL metadata changed for {existing['source_id']}")
                response = self.writer.write_bytes(f"sources/metadata/{existing['source_id']}{self._response_suffix(url)}", raw)
                catalog.update_source(existing["source_id"], original_response_path=str(response))
                self._save(catalog)
            source_id = self._download(catalog, existing["source_id"])
            self._probe(catalog, source_id)
            return source_id
        info, raw, _ = self.commons.fetch(url)
        record = {
            "schema_version": 1, **info, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "original_response_path": "", "attribution_path": "", "media_path": "", "sha256": "",
            "bytes": 0, "visual_review": self._pending(), "aliases": [],
        }
        source, _ = catalog.add_source(record)
        response = self.writer.write_bytes(f"sources/metadata/{source['source_id']}{self._response_suffix(url)}", raw)
        catalog.update_source(source["source_id"], original_response_path=str(response))
        self._save(catalog)
        source_id = self._download(catalog, source["source_id"])
        self._probe(catalog, source_id)
        return source_id

    def _complete(self, source: dict) -> bool:
        complete = all(source.get(key) and Path(source[key]).is_file() for key in ("media_path", "original_response_path", "probe_path", "contact_sheet_path"))
        if not complete:
            return False
        media_path = Path(source["media_path"])
        if media_path.stat().st_size != source.get("bytes") or self.reader.sha256(media_path) != source.get("sha256"):
            raise CatalogConflictError(f"media fingerprint mismatch for {source['source_id']}")
        expected = self._expected_size(source)
        return expected is None or media_path.stat().st_size == expected

    def delete(self, source_ids: list[str]) -> SourceFetchCdto:
        result = SourceFetchCdto()
        catalog = self.mapper.to_entity(self.reader.load())
        for source_id in source_ids:
            try:
                catalog.remove_source(source_id)
                self._save(catalog)
                for relative in (f"sources/{source_id}", f"previews/{source_id}"):
                    path = self.writer.resolve(relative)
                    if path.is_dir():
                        shutil.rmtree(path)
                metadata = self.writer.resolve("sources/metadata")
                if metadata.is_dir():
                    for path in metadata.glob(f"{source_id}.*"):
                        if path.is_file():
                            path.unlink()
                result.source_ids.append(source_id)
            except Exception as error:
                result.errors[source_id] = str(error)
        return result

    def sheets(self, source_id: str, interval: float) -> SourceFetchCdto:
        catalog = self.mapper.to_entity(self.reader.load())
        source = catalog._source(source_id)
        self.media.review_sheets(Path(source["media_path"]), self.writer.resolve(f"previews/{source_id}/review"), interval)
        return SourceFetchCdto(source_ids=[source_id])

    def review(self, review_path: str) -> SourceFetchCdto:
        data = self.reader.read_json(review_path)
        catalog = self.mapper.to_entity(self.reader.load())
        for key in ("full_body", "occlusion", "stability"):
            if data.get(key) not in ("pass", "fail", "pending"):
                raise ValueError(f"invalid visual status: {key}")
        if not data.get("reviewer") or not data.get("reviewed_at") or not data.get("evidence"):
            raise ValueError("visual review requires reviewer, time and evidence")
        visual = {key: data[key] for key in ("full_body", "occlusion", "stability", "reviewer", "reviewed_at", "evidence")}
        visual["evidence_sha256"] = self._evidence_hashes(visual["evidence"])
        catalog.update_source(data["source_id"], visual_review=visual)
        self._save(catalog)
        return SourceFetchCdto(source_ids=[data["source_id"]])

    def download_missing(self, delay: float = 10.0) -> SourceFetchCdto:
        result = SourceFetchCdto()
        catalog = self.mapper.to_entity(self.reader.load())
        for index, source in enumerate(catalog.sources):
            if source.get("media_path") and Path(source["media_path"]).exists():
                continue
            try:
                if index:
                    time.sleep(delay)
                source_id = self._download(catalog, source["source_id"])
                self._probe(catalog, source_id)
                result.downloaded.append(source_id)
                result.probed.append(source_id)
            except Exception as error:
                result.errors[source["source_id"]] = str(error)
        return result

    def probe_all(self) -> SourceFetchCdto:
        result = SourceFetchCdto()
        catalog = self.mapper.to_entity(self.reader.load())
        for source in catalog.sources:
            try:
                self._probe(catalog, source["source_id"])
                self._save(catalog)
                result.probed.append(source["source_id"])
            except Exception as error:
                result.errors[source["source_id"]] = str(error)
        return result

    def _download(self, catalog, source_id: str) -> str:
        source = catalog._source(source_id)
        if source.get("media_path") and Path(source["media_path"]).exists():
            existing = Path(source["media_path"])
            expected = self._expected_size(source)
            if expected is None or existing.stat().st_size == expected:
                return source_id
            quarantine = self.writer.resolve(f"quarantine/sources/{source_id}/incomplete{existing.suffix}")
            quarantine.parent.mkdir(parents=True, exist_ok=True)
            os.replace(existing, quarantine)
            sheet = self.writer.resolve(f"previews/{source_id}/contact_sheet.jpg")
            if sheet.is_file():
                os.replace(sheet, self.writer.resolve(f"quarantine/sources/{source_id}/incomplete_contact_sheet.jpg"))
            catalog.update_source(source_id, media_path="", sha256="", bytes=0, contact_sheet_path="")
            self._save(catalog)
        suffix = Path(urllib.parse.urlsplit(source["original_url"]).path).suffix.lower()
        if suffix == ".m4s":
            suffix = ".mp4"
        if suffix not in (".ogv", ".webm", ".mp4", ".mov"):
            raise ValueError(f"unsupported video extension: {suffix}")
        destination = self.writer.resolve(f"sources/{source_id}/original{suffix}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        receipt = None
        if not destination.exists():
            receipt = self.commons.download(source["original_url"], destination, headers=self._download_headers(source))
        if receipt:
            receipt_path = self.writer.write_bytes(
                f"sources/{source_id}/download_receipt.json",
                json.dumps(receipt, ensure_ascii=False, indent=2).encode("utf-8"),
            )
            catalog.update_source(source_id, download_receipt_path=str(receipt_path))
        sha = self.reader.sha256(destination)
        if source.get("sha256") and sha != source["sha256"]:
            quarantine = self.writer.resolve(f"quarantine/sources/{source_id}/changed{suffix}")
            quarantine.parent.mkdir(parents=True, exist_ok=True)
            os.replace(destination, quarantine)
            raise CatalogConflictError(f"changed content for {source_id}; download quarantined at {quarantine}")
        duplicate = catalog.find_source(sha256=sha)
        if duplicate and duplicate["source_id"] != source_id:
            alias = {key: source.get(key, "") for key in ("source_id", "page_url", "original_url", "original_response_path", "retrieved_at")}
            if receipt:
                alias["download_receipt_path"] = source.get("download_receipt_path", "")
            quarantine = self.writer.resolve(f"quarantine/sources/{source_id}/duplicate{suffix}")
            quarantine.parent.mkdir(parents=True, exist_ok=True)
            os.replace(destination, quarantine)
            catalog.merge_source(duplicate["source_id"], source_id, alias)
            self._save(catalog)
            return duplicate["source_id"]
        catalog.update_source(source_id, media_path=str(destination), sha256=sha, bytes=destination.stat().st_size)
        self._save(catalog)
        return source_id

    def _probe(self, catalog, source_id: str) -> None:
        source = catalog._source(source_id)
        media_path = Path(source["media_path"])
        probe_path = self.writer.resolve(f"previews/{source_id}/probe.json")
        technical = self.media.probe(media_path, probe_path)
        sheet_path = self.writer.resolve(f"previews/{source_id}/contact_sheet.jpg")
        if not sheet_path.is_file() or self.reader.sha256(media_path) != source.get("sha256"):
            self.media.contact_sheet(media_path, sheet_path, technical["duration"])
        catalog.update_source(source_id, technical=technical, probe_path=str(probe_path), contact_sheet_path=str(sheet_path))
        self._save(catalog)

    def _evidence_hashes(self, evidence: list[str]) -> dict[str, str]:
        hashes = {}
        for item in evidence:
            path = Path(item)
            if path.is_file():
                hashes[item] = self.reader.sha256(path)
        return hashes

    def _save(self, catalog) -> None:
        catalog.validate()
        self.writer.save(self.mapper.to_dao(catalog))

    def _download_headers(self, source: dict) -> dict | None:
        response_path = Path(source.get("original_response_path", ""))
        if response_path.suffix != ".json" or not response_path.is_file():
            return None
        try:
            data = self.reader.read_json(response_path)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None
        download = data.get("requested_downloads", [{}])[0]
        candidates = [download, *(download.get("requested_formats") or data.get("requested_formats") or [])]
        for candidate in candidates:
            if candidate.get("url") == source["original_url"]:
                return candidate.get("http_headers")
        return None

    def _expected_size(self, source: dict) -> int | None:
        response_path = Path(source.get("original_response_path", ""))
        if response_path.suffix != ".json" or not response_path.is_file():
            return None
        try:
            data = self.reader.read_json(response_path)
            return int(data["query"]["pages"][0]["imageinfo"][0]["size"])
        except (KeyError, IndexError, TypeError, ValueError):
            return None

    @staticmethod
    def _response_suffix(url: str) -> str:
        return ".json" if urllib.parse.urlsplit(url).netloc in {"commons.wikimedia.org", "v.qq.com", "www.bilibili.com", "bilibili.com"} else ".html"

    @staticmethod
    def _pending():
        from libs.domain.value_objects.catalog__valueobject import pending_visual
        return pending_visual()
