import json
from pathlib import Path

import pytest

from libs.infrastructure.daos.catalog__dao import CatalogDao
from libs.infrastructure.errors.catalog__error import CatalogPathError
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


def test_atomic_roundtrip_and_root_paths(tmp_path: Path):
    writer = CatalogWriter(tmp_path)
    writer.initialize()
    writer.save(CatalogDao())
    assert CatalogReader(tmp_path).load() == CatalogDao()
    assert json.loads((tmp_path / "catalog" / "catalog.json").read_text(encoding="utf-8"))["schema_version"] == 1
    assert writer.resolve("clips/a.json").is_relative_to(tmp_path)


def test_similar_prefix_and_parent_escape_are_rejected(tmp_path: Path):
    writer = CatalogWriter(tmp_path / "motion_library")
    with pytest.raises(CatalogPathError):
        writer.resolve("../motion_library_evil/file.json")
    with pytest.raises(CatalogPathError):
        writer.resolve("a/../../outside.json")


def test_sha256_uses_actual_bytes(tmp_path: Path):
    path = tmp_path / "视频.txt"
    path.write_bytes(b"abc")
    assert CatalogReader.sha256(path) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
