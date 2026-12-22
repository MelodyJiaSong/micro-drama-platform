"""Disk contracts for one drama's recorded game references."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

CAPTURE_INDEX = "0_research/game_capture/_internal/index.json"
CAPTURE_ROUTE = "/game-capture"
CAPTURE_KEY = "game_capture"
LEDGER = "register.json"
SceneId = Annotated[str, Field(pattern=r"^G[0-9]{3,5}$")]
Key = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")]
Round = Annotated[str, Field(pattern=r"^r[0-9]{2,5}$")]
Name = Annotated[str, Field(min_length=1, max_length=160)]
Note = Annotated[str, Field(min_length=1, max_length=2000)]
Filename = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,96}\.[a-z0-9]{2,5}$")]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Decision = Literal["keep", "retake", "approve"]
Kind = Literal["image", "audio", "video", "dialogue"]
FORMATS = {
    "image": (".png", ".jpg", ".jpeg", ".webp"),
    "audio": (".wav", ".mp3", ".m4a", ".ogg", ".flac"),
    "video": (".mp4", ".webm"),
}


class CaptureDataError(Exception):
    def __init__(self, message: str, status: int = 422) -> None:
        super().__init__(message)
        self.status = status


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Scene(Record):
    id: SceneId
    title: Name
    chapter: Name = "未分关卡"
    place: str = ""


class CaptureIndex(Record):
    version: Literal[1]
    game: Name
    edition: Name
    scenes: list[Scene] = Field(min_length=1)
    preview_scene: SceneId | None = None
    preview_scenes: list[SceneId] = Field(default_factory=list)


class Requirement(Record):
    id: Key
    label: Name
    kind: Kind
    hint: Note
    min_count: int = Field(default=1, ge=1, le=500)
    conditional: bool = False
    subjects: list[Name] = Field(default_factory=list)


class Sample(Record):
    file: Filename
    category: Key
    title: Name
    at_ms: int = Field(ge=0)
    note: Note
    sha256: Digest


class CapturePlan(Record):
    start: Note
    stop: Note
    place: str = ""
    map_ref: str = ""
    checks: list[Requirement] = Field(min_length=1, max_length=40)
    sample_source: str = ""
    samples: list[Sample] = Field(default_factory=list)


class Entry(Record):
    id: Key
    category: Key
    title: Name
    file: Filename
    at_ms: int = Field(ge=0)
    end_ms: int | None = Field(default=None, ge=0)
    subject: str = ""
    view: str = ""
    speaker: str = ""
    text: str = ""
    note: str = ""
    replaces: str = ""
    before: str = ""
    focus: list[int] | None = Field(default=None, min_length=4, max_length=4)


class Batch(Record):
    scene: SceneId
    source: Note
    resume: Note
    limits: str = ""
    view_limits: dict[Name, Note] = Field(default_factory=dict)
    skipped: dict[Key, Note] = Field(default_factory=dict)
    items: list[Entry] = Field(max_length=1000)


class Receipt(Record):
    batch: Round
    date: Name
    manifest: Batch
    hashes: dict[Filename, Digest]


class Feedback(Record):
    date: Name
    target: str
    action: Decision
    note: str
    fingerprint: Digest


class Register(Record):
    version: Literal[1] = 1
    receipts: list[Receipt] = Field(default_factory=list)
    feedback: list[Feedback] = Field(default_factory=list)


class Moment(Record):
    frame: int = Field(ge=0)
    at_ms: int = Field(ge=0)
    label: Name
    file: Annotated[str, Field(pattern=r"^f[0-9]{1,12}\.png$")]
    sha256: Digest


class ActionFrames(Record):
    note: Note
    moments: list[Moment] = Field(min_length=2, max_length=12)


class Adaptation(Record):
    episode: Annotated[str, Field(pattern=r"^ep[0-9]{2,5}$")]
    preview: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")]
    scene: Annotated[str, Field(pattern=r"^s[1-9][0-9]*$")]
    links: dict[Key, list[Annotated[str, Field(pattern=r"^st[1-9][0-9]*$")]]]


class Continuity(Record):
    """Optional, derived references. Neither a new capture nor a review decision."""
    version: Literal[1]
    batch: Round
    actions: dict[Key, ActionFrames] = Field(default_factory=dict)
    adaptation: Adaptation | None = None


class ScreenTest(Record):
    code: Annotated[str, Field(pattern=r"^[A-Z]{1,4}[1-9][0-9]?$")]
    trait: Name
    note: Name
    sha256: Digest


class CastingRole(Record):
    name: Name
    subject: Name
    character: Annotated[str, Field(pattern=r"^[cm][0-9]{1,4}_[\w-]{1,60}$")]
    caption: Name
    # Keep earlier rounds available for direct comparison with new portraits.
    options: list[ScreenTest] = Field(min_length=1, max_length=64)


class CastingIndex(Record):
    """An independent selection of dramatised portraits, outside the game ledger."""
    version: Literal[1]
    scene: SceneId
    edition: Annotated[str, Field(pattern=r"^v[1-9][0-9]{0,3}$")]
    roles: list[CastingRole] = Field(min_length=1, max_length=20)
