import json
import os
from pathlib import Path

from libs.common.constants import LIBRARY_DIRS
from libs.common.record_schema import validate_catalog_structure
from libs.infrastructure.daos.catalog__dao import CatalogDao
from libs.infrastructure.errors.catalog__error import CatalogPathError, CatalogWriteValidationError

RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


class CatalogWriter:
    def __init__(self, root: Path):
        self.root = root.resolve()

    def initialize(self) -> None:
        for name in LIBRARY_DIRS:
            self.resolve(name).mkdir(parents=True, exist_ok=True)

    def resolve(self, relative: str | Path) -> Path:
        candidate = Path(relative)
        if candidate.is_absolute() and candidate.drive.lower() != self.root.drive.lower():
            raise CatalogPathError(f"path escapes data root: {relative}")
        self._validate_names(candidate)
        target = candidate.resolve() if candidate.is_absolute() else (self.root / candidate).resolve()
        if not target.is_relative_to(self.root):
            raise CatalogPathError(f"path escapes data root: {relative}")
        return target

    @staticmethod
    def _validate_names(path: Path) -> None:
        for part in path.parts:
            if part.endswith((".", " ")) or part.split(".", 1)[0].upper() in RESERVED:
                raise CatalogPathError(f"invalid Windows path component: {part}")

    def write_bytes(self, relative: str | Path, data: bytes) -> Path:
        path = self.resolve(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        with temporary.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        return path

    def save(self, dao: CatalogDao) -> None:
        self.initialize()
        payload = {"schema_version": 1, "sources": dao.sources, "clips": dao.clips, "motions": dao.motions}
        path = self.resolve("catalog/catalog.json")
        temporary = path.with_suffix(".json.tmp")
        with temporary.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            validate_catalog_structure(payload)
        except ValueError as error:
            raise CatalogWriteValidationError(str(error)) from error
        os.replace(temporary, path)
