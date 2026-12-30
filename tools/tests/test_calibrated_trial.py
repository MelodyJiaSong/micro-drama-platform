from copy import deepcopy
from pathlib import Path
import json
import pytest
from tools import preview_handoff as check
from tools.cut_continuity import run_pair


@pytest.mark.parametrize("key", [
    "grip-side", "bag-side", "relative-height", "fixed-pair", "debris-reset", "path-insert",
    "guide-spill", "action-twice", "route-cut", "missing-transfer", "foley-hit",
])
def test_bound_validation_reads_pixels_or_prompt(tmp_path: Path, key: str) -> None:
    cases = check.ROOT / "ai_videos" / "_internal" / "eval_cases" / key
    for side, expected in [("before", False), ("after", True)]:
        sample = cases / side
        folder = tmp_path / ("x" if expected else "y")
        folder.mkdir()
        for path in sample.iterdir():
            if path.suffix in (".json", ".png") and path.name != "prompt.png":
                (folder / path.name).write_bytes(path.read_bytes())
        assert run_pair(folder, key) is expected


def test_trial_pair_requires_one_camera_and_same_shot() -> None:
    base = dict(id="A", seconds=4, shots=[dict(item=1, staging=dict(key="scene-shot", camera="camera"))],
                space=dict(calibrationSha256="original"))
    alt = dict(deepcopy(base), id="B")
    base["alternatives"] = [alt]
    assert list(check.trial_versions([base])) == [(0, alt)]
    for field, value in (("id", "A"), ("seconds", 5), ("space", {"calibrationSha256": "another"})):
        with pytest.raises(ValueError):
            list(check.trial_versions([dict(base, alternatives=[dict(alt, **{field: value})])]))
    alt["shots"][0]["staging"]["camera"] = "elsewhere"
    with pytest.raises(ValueError):
        list(check.trial_versions([base]))


def test_local_files_are_checked_and_cannot_leak_into_upload(tmp_path: Path) -> None:
    retained = []
    for label, role in (("本地空景", "场景主图"), ("本地机位", "机位位置图")):
        f = tmp_path / label
        f.write_bytes(label.encode())
        retained.append(dict(path=f.name, sha256=check.digest(f), tag=label, kind="image", role=role))
    scene = dict(purpose="camera-view", calibration="frozen", master={"wide": "wide"}, localReferences=retained)
    group = dict(id="A", shots=[{}], space=scene, inputs=[dict(role="场景外观", sha256="art")])
    assert check.spatial_files(group, tmp_path.joinpath) == [*group["inputs"], *retained]
    group["inputs"].append(dict(role="其它", sha256=retained[-1]["sha256"]))
    with pytest.raises(ValueError, match="误入上传"):
        check.spatial_files(group, tmp_path.joinpath)
    group["inputs"].pop()
    (tmp_path / "本地机位").write_bytes(b"changed")
    with pytest.raises(ValueError, match="失效"):
        check.spatial_files(group, tmp_path.joinpath)
