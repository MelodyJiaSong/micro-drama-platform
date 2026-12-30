from __future__ import annotations

from pathlib import Path

from libs.common import drama_layout as dl


def _mk(base: Path, *rel: str) -> None:
    for r in rel:
        p = base / r
        if r.endswith(".md"):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x", encoding="utf-8")
        else:
            p.mkdir(parents=True, exist_ok=True)


def test_legacy_flat_dirs_do_not_select_another_layout(tmp_path: Path) -> None:
    d = tmp_path / "legacy"
    _mk(d, "characters", "scenes", "episodes")
    assert dl.characters_dir(d) == d / "2_世界观人设/characters"
    assert dl.background_dir(d) == d / "2_世界观人设/background"
    assert dl.episodes_dir(d) == d / "episodes"


def test_world_stage_layout(tmp_path: Path) -> None:
    d = tmp_path / "staged"
    _mk(d, "2_世界观人设/characters", "2_世界观人设/background", "2_世界观人设/props")
    assert dl.characters_dir(d) == d / "2_世界观人设" / "characters"
    assert dl.background_dir(d) == d / "2_世界观人设" / "background"
    assert dl.props_dir(d) == d / "2_世界观人设" / "props"


def test_episodes_live_at_the_drama_root_only(tmp_path: Path) -> None:
    # The removed stage folders are no longer consulted.
    d = tmp_path / "old_stages"
    _mk(d, "4_剧本/episodes", "5_6_分镜与prompt/episodes/ep01/shots/shot01")
    assert dl.episodes_dir(d) == d / "episodes"


def test_staged_wins_when_both_present(tmp_path: Path) -> None:
    d = tmp_path / "both"
    _mk(d, "characters", "2_世界观人设/characters")
    assert dl.characters_dir(d) == d / "2_世界观人设/characters"


def test_new_project_uses_same_layout(tmp_path: Path) -> None:
    d = tmp_path / "empty"
    d.mkdir()
    assert dl.characters_dir(d) == d / "2_世界观人设/characters"


def test_episode_shot_dirs_ignores_old_shot_folders(tmp_path: Path) -> None:
    ep = tmp_path / "drama" / "episodes" / "ep01"
    _mk(ep, "shots/shot01", "prompts/shot02")
    assert dl.episode_shot_dirs(ep) == []
    from tools.tests.registered_episode import register_episode

    _mk(ep, "scenes/s2/shots/st1", "scenes/ep01_s1/shots/st10", "scenes/ep01_s1/shots/st2",
        "scenes/ep01_s1/shots/st80", "scenes/ep01_s2/shots/st1")
    assert dl.episode_shot_dirs(ep) == []
    register_episode(ep, [dict(id="ep01_s1", shots=[dict(id=f"st{i}") for i in range(1, 11)]),
                          dict(id="ep01_s2", shots=[dict(id="st1")])])
    assert [p.relative_to(ep).as_posix() for p in dl.episode_shot_dirs(ep)] == [
        "scenes/ep01_s1/shots/st2", "scenes/ep01_s1/shots/st10", "scenes/ep01_s2/shots/st1",
    ]
