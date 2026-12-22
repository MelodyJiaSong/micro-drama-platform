import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from libs.infrastructure.daos.catalog__dao import CatalogDao
from libs.infrastructure.errors.catalog__error import CatalogPathError, CatalogWriteValidationError
from libs.infrastructure.writers.catalog__writer import CatalogWriter


def test_write_failures_preserve_existing_formal_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    writer = CatalogWriter(tmp_path)
    writer.save(CatalogDao())
    formal = tmp_path / "catalog" / "catalog.json"
    before = formal.read_bytes()

    def fail_replace(source, destination):
        raise OSError("injected replace failure")

    monkeypatch.setattr(os, "replace", fail_replace)
    with pytest.raises(OSError, match="injected"):
        writer.save(CatalogDao())

    assert formal.read_bytes() == before
    assert json.loads(formal.read_text(encoding="utf-8"))["sources"] == []


def test_fsync_failure_preserves_existing_formal_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    writer = CatalogWriter(tmp_path)
    writer.save(CatalogDao())
    formal = tmp_path / "catalog" / "catalog.json"
    before = formal.read_bytes()

    def fail_fsync(descriptor):
        raise OSError("injected fsync failure")

    monkeypatch.setattr(os, "fsync", fail_fsync)
    with pytest.raises(OSError, match="injected"):
        writer.save(CatalogDao(sources=[{"title": "new"}]))

    assert formal.read_bytes() == before


def test_serialization_failure_preserves_existing_formal_file(tmp_path: Path):
    writer = CatalogWriter(tmp_path)
    writer.save(CatalogDao())
    formal = tmp_path / "catalog" / "catalog.json"
    before = formal.read_bytes()

    with pytest.raises(TypeError):
        writer.save(CatalogDao(sources=[{"not_json": object()}]))

    assert formal.read_bytes() == before


def test_invalid_record_is_rejected_before_atomic_replace(tmp_path: Path):
    writer = CatalogWriter(tmp_path)
    writer.save(CatalogDao())
    formal = tmp_path / "catalog" / "catalog.json"
    before = formal.read_bytes()

    with pytest.raises(CatalogWriteValidationError):
        writer.save(CatalogDao(sources=[{"schema_version": 1, "unknown": True}]))

    assert formal.read_bytes() == before


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows NTFS path semantics")
def test_windows_case_and_separator_aliases_resolve_to_same_file(tmp_path: Path):
    writer = CatalogWriter(tmp_path)
    clips = tmp_path / "clips"
    clips.mkdir()
    first = writer.resolve("clips/Clip.JSON")
    first.write_text("content", encoding="utf-8")
    second = writer.resolve(r"clips\clip.json")

    assert first.read_text(encoding="utf-8") == second.read_text(encoding="utf-8") == "content"
    assert os.path.samefile(first, second)


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows UNC semantics")
def test_external_unc_is_rejected_before_path_resolution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    writer = CatalogWriter(tmp_path)

    def fail_resolve(path):
        raise AssertionError("external path resolution would perform I/O")

    monkeypatch.setattr(Path, "resolve", fail_resolve)
    with pytest.raises(CatalogPathError):
        writer.resolve(r"\\server\share\outside.json")


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows reserved-name semantics")
def test_windows_reserved_name_is_rejected_before_write(tmp_path: Path):
    writer = CatalogWriter(tmp_path)
    with pytest.raises(CatalogPathError):
        writer.resolve("clips/CON.json")


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows junction semantics")
def test_junction_escape_is_rejected_using_real_target(tmp_path: Path):
    root = tmp_path / "motion_library"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    junction = root / "junction"
    result = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(junction), str(outside)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.skip(f"cannot create junction: {result.stdout}{result.stderr}")

    with pytest.raises(CatalogPathError):
        CatalogWriter(root).resolve("junction/escape.json")
    assert not (outside / "escape.json").exists()
