from dataclasses import dataclass
from pathlib import Path

from libs.common.game_capture import CaptureIndex, CapturePlan, CastingIndex, Continuity, Register, Scene


@dataclass(frozen=True)
class CastingDao:
    index: CastingIndex
    characters: str
    folder: str
    download: str
    originals: dict[str, str]


@dataclass(frozen=True)
class GameCaptureDao:
    folder: Path
    relative: str
    index: CaptureIndex
    scene: Scene
    plan: CapturePlan
    register: Register
    issues: dict[str, str]
    revision: str
    fingerprint: str
    guide: str
    prompt: str
    pending: bool
    continuity: Continuity | None = None
    continuity_issue: str = ""
    casting: CastingDao | None = None
    casting_issue: str = ""
    review_after: str = ""
