"""剧级制作源统一放在 2_世界观人设 下，镜头按分集主版登记寻址。"""
from __future__ import annotations

from pathlib import Path
from libs.common.production_key import BACKGROUND_DIR_NAME

SHOTS_DIR_NAME: str = "shots"
EPISODES_DIR_NAME: str = "episodes"

WORLD_STAGE: str = "2_世界观人设"

EQUIPMENT_DIR_NAME: str = "equipment"
# Per-character loadout tables beside the category / slot folders — never an item.
EQUIPMENT_LOADOUTS_DIR_NAME: str = "loadouts"


def is_equipment_tool_dir(name: str) -> bool:
    """A folder under `equipment/` that holds no items, at any depth: `loadouts/`,
    and anything `_`- or `.`-prefixed. Every other unkeyed folder (a category
    `板甲/`, a slot `胸/` — per-drama, any nesting) is walked through to its items."""
    return name == EQUIPMENT_LOADOUTS_DIR_NAME or name.startswith((".", "_"))


def _sources(owner: Path) -> Path:
    from libs.common.drama_ref import SERIES_SHARED_DIR_NAME
    return owner if owner.name == SERIES_SHARED_DIR_NAME else owner / WORLD_STAGE


def characters_dir(drama_dir: Path) -> Path:
    return _sources(drama_dir) / "characters"


def character_card_owner(root: Path, rel: str) -> str | None:
    """Return the drama or series owner only for a card in its canonical source directory."""
    from libs.common import drama_ref
    from libs.common.asset_group import is_character_name

    parts = rel.split("/")
    depth = drama_ref.asset_root_depth(root, parts)
    if depth is None or any(p in {"", ".", ".."} or "\\" in p for p in parts):
        return None
    owner = Path(*parts[:depth])
    card = Path(*parts)
    parent = card.parent
    if not is_character_name(card.name):
        return None
    base = characters_dir(owner)
    if parent == base or (parent.parent == base and not is_character_name(parent.name)):
        return owner.as_posix()
    return None


def background_dir(drama_dir: Path) -> Path:
    return _sources(drama_dir) / BACKGROUND_DIR_NAME


def episode_shot_dirs(episode: Path) -> list[Path]:
    from tools.episode_shots import episode_shot_dirs as registered_dirs

    if not (episode / "_internal/scene_assets.json").is_file():
        return []
    return [p for p in registered_dirs(episode)
            if p.is_dir() and not p.is_symlink() and p.resolve().is_relative_to(episode.resolve())]


def props_dir(drama_dir: Path) -> Path:
    return _sources(drama_dir) / "props"


def equipment_dir(drama_dir: Path) -> Path:
    return _sources(drama_dir) / EQUIPMENT_DIR_NAME


def episodes_dir(drama_dir: Path) -> Path:
    return drama_dir / EPISODES_DIR_NAME
