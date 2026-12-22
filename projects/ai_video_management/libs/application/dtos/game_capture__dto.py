from dataclasses import dataclass
from typing import Any, Literal

from libs.common.game_capture import Decision


@dataclass(frozen=True)
class GameCaptureQdto:
    content: dict[str, Any]


@dataclass(frozen=True)
class GameCaptureCdto:
    drama: str
    scene: str
    revision: str
    action: Literal["ingest"] | Decision
    target: str
    note: str
