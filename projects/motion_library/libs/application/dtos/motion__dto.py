from dataclasses import dataclass, field


@dataclass(frozen=True)
class MotionCdto:
    motion_ids: list[str] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)
