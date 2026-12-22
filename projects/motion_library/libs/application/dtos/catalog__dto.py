from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogQdto:
    sources: int
    clips: int
    motions: int
    by_status: dict[str, int]
    pending_visual: int


@dataclass(frozen=True)
class InitializeCdto:
    data_root: str
    existing_motions: list[str]
