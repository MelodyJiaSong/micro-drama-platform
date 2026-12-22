import hashlib
import json
from pathlib import Path
from typing import Any

from libs.infrastructure.daos.catalog__dao import CatalogDao


class CatalogReader:
    def __init__(self, root: Path):
        self.root = root

    def load(self) -> CatalogDao:
        path = self.root / "catalog" / "catalog.json"
        if not path.exists():
            return CatalogDao()
        data = json.loads(path.read_text(encoding="utf-8"))
        if set(data) != {"schema_version", "sources", "clips", "motions"} or data["schema_version"] != 1:
            raise ValueError("invalid catalog envelope")
        return CatalogDao(data["sources"], data["clips"], data["motions"])

    @staticmethod
    def sha256(path: str | Path) -> str:
        digest = hashlib.sha256()
        with Path(path).open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    @staticmethod
    def read_json(path: str | Path) -> dict[str, Any]:
        return json.loads(Path(path).read_text(encoding="utf-8"))
