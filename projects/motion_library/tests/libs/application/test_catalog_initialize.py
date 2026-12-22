from pathlib import Path

from libs.application.commands import catalog__command as command_module
from libs.application.commands.catalog__command import CatalogCommand
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.application.queries.catalog__query import CatalogQuery
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


def test_real_builder_roundtrip_and_idempotent_initialize(tmp_path: Path, monkeypatch):
    engine = tmp_path / "engine"
    media = engine / "downloads" / "source_videos"
    media.mkdir(parents=True)
    (media / "weng_chun_throw.ogv").write_bytes(b"weng")
    (media / "beijing_wushu.ogv").write_bytes(b"beijing")
    monkeypatch.setattr(command_module, "ENGINE_ROOT", engine)

    root = tmp_path / "data"
    reader = CatalogReader(root)
    writer = CatalogWriter(root)
    mapper = CatalogMapper()
    command = CatalogCommand(root, reader, writer, mapper)
    query = CatalogQuery(reader, mapper)

    first = command.initialize()
    formal = root / "catalog" / "catalog.json"
    first_bytes = formal.read_bytes()
    first_mtime = formal.stat().st_mtime_ns
    second = command.initialize()
    status = query.status()

    assert first == second
    assert len(first.existing_motions) == 3
    assert formal.read_bytes() == first_bytes
    assert formal.stat().st_mtime_ns == first_mtime
    assert (status.sources, status.clips, status.motions) == (2, 3, 3)
    assert status.by_status == {"candidate": 3}
    assert status.pending_visual == 3
