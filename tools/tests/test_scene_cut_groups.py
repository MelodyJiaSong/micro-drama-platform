"""剪辑、整集与审查共同拒绝越过登记的条，不把缺少转写当作无对白。"""
import json
from pathlib import Path

import pytest

from tools import scene_cut
from tools.tests.registered_episode import register_episode


def test_take_dir_only_accepts_shots_for_expected_stage(tmp_path: Path) -> None:
    scene = tmp_path / "ep01_s1"
    (scene / "groups/g1/renders/20261107-120000_abcd1234").mkdir(parents=True)
    take = "20261107-120500_ef567890"
    expected = scene / "shots/st4/renders" / take
    expected.mkdir(parents=True)
    ev = {"shot": "st4", "take": take}
    assert scene_cut.take_dir(scene, ev, "final") == expected
    for bad in (dict(ev, group="g1"), dict(ev, group=None), dict(ev, shot="../st4"),
                dict(ev, take="../" + take), dict(ev, take="20261107-120000_abcd1234", group="g1")):
        with pytest.raises(SystemExit):
            scene_cut.take_dir(scene, bad, "final")
    with pytest.raises(SystemExit):
        scene_cut.take_dir(scene, ev, "draft")


def test_cut_event_must_be_registered(tmp_path: Path) -> None:
    ep = tmp_path / "example/episodes/ep01"
    register_episode(ep, [dict(id="ep01_s1", shots=[dict(id="st1")])])
    file = ep / "scenes/ep01_s1/edit/final/cut_v1.json"
    file.parent.mkdir(parents=True)
    for event in (dict(shot="st1", group="g1"), dict(shot="st2"), dict(shot="st1", group=None, placeholder=True)):
        file.write_text(json.dumps(dict(stage="final", events=[event])), encoding="utf8")
        with pytest.raises(SystemExit, match="已登记的单镜"):
            scene_cut.load_cut(file)
    file.write_text(json.dumps(dict(stage="final", events=[dict(shot="st1")])), encoding="utf8")
    assert scene_cut.load_cut(file)[1] == file.parents[2]


def test_annotate_skips_unregistered_and_marks_asr_missing(tmp_path: Path, monkeypatch) -> None:
    ep = tmp_path / "example/episodes/ep01"
    register_episode(ep, [dict(id="ep01_s1", shots=[dict(id="st1")])])
    folders = [ep / "scenes/ep01_s1" / key / "renders/20261107-120000_abcd1234"
               for key in ["shots/st1", "shots/st2", "groups/g1"]]
    for folder in folders:
        folder.mkdir(parents=True)
        (folder / "video.mp4").write_bytes(b"test")
    monkeypatch.setattr(scene_cut, "ff", lambda _: "")
    monkeypatch.setattr(scene_cut, "probe", lambda _: {"format": {"duration": 3}})
    scene_cut.annotate(ep, "ep01_s1", [])
    ann = folders[0] / "annotation.json"
    data = json.loads(ann.read_bytes())
    assert "未做" in data["asr"] and not data["words"]
    assert all(not (f / "annotation.json").exists() for f in folders[1:])
    video = folders[0] / "video.mp4"
    digest = scene_cut.sha256(video)
    data.update(asr="historical", words=[{"w": "不可信"}])
    ann.write_text(json.dumps(data), encoding="utf8")
    scene_cut.annotate(ep, "ep01_s1", [])
    assert json.loads(ann.read_bytes()) == data
    assert scene_cut.current_annotation(video, digest)["words"] == []
    data.update(asr="media_generation_service", words=[{"w": "当前条"}])
    ann.write_text(json.dumps(data), encoding="utf8")
    assert scene_cut.current_annotation(video, digest)["words"] == data["words"]
    assert scene_cut.current_annotation(video, "f" * 64)["words"] == []


def test_gate_cannot_be_skipped_by_passing_text(tmp_path, monkeypatch):
    monkeypatch.setattr(scene_cut, "check", lambda *a, **kw: [])
    monkeypatch.setattr(scene_cut, "load_cut", lambda path: ({"stage": "final"}, tmp_path))
    monkeypatch.setattr(scene_cut, "gate_blocks", lambda *a: ["missing review"])
    with pytest.raises(SystemExit, match="qc.py gate"):
        scene_cut.render(tmp_path / "cut.json")
