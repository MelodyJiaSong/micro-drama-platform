from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceFetchCdto:
    source_ids: list[str] = field(default_factory=list)
    downloaded: list[str] = field(default_factory=list)
    probed: list[str] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)
