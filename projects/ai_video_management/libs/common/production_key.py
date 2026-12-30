from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

SCENES_DIR_NAME = "scenes"
BACKGROUND_DIR_NAME = "background"
SCENE_ID_RE = re.compile(r"[A-Za-z0-9_-]+_s[1-9]\d*\Z")
SHOT_ID_RE = re.compile(r"st[1-9]\d*\Z")
# A prefix such as "generator_" is not part of the registered key.
SHOT_KEY_HINT_RE = re.compile(r"(?<![a-z0-9])ep\d+_s(?!hot)\d*|_s\d+_st\d*", re.I)


@dataclass(frozen=True)
class ShotKey:
    value: str


def folder_shot_key(folder: Path) -> ShotKey | None:
    if (folder.parent.name != "shots" or folder.parent.parent.parent.name != SCENES_DIR_NAME
            or not SHOT_ID_RE.fullmatch(folder.name) or not SCENE_ID_RE.fullmatch(folder.parent.parent.name)):
        return None
    return ShotKey(f"{folder.parent.parent.name}_{folder.name}")


def shot_identity(folder: Path) -> str:
    key = folder_shot_key(folder)
    return key.value if key else folder.name
