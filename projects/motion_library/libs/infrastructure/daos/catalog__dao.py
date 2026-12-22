from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class CatalogDao:
    sources: list[dict[str, Any]] = field(default_factory=list)
    clips: list[dict[str, Any]] = field(default_factory=list)
    motions: list[dict[str, Any]] = field(default_factory=list)
