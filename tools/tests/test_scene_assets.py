import json

import pytest

from tools.asset_registry import digest
from tools.scene_assets import FILE, check_selection


def test_local_board_projects_backgrounds_and_checks_the_index(tmp_path):
    from types import SimpleNamespace
    from tools import scene_assets as sa

    folder = tmp_path / "_internal/scene_shots"
    folder.mkdir(parents=True)
    # Local numbering checks cannot depend on a historical alias file.
    shots = [dict(id=f"st{i}", references=[dict(path=path, role="空间参考", name=path[:-4])])
             for i, path in enumerate(["hall.png", "bed.png", "hall.png"], 1)]
    board = dict(id="board", shots=shots, reviewed=False, adopted=[])
    sheet = dict(id="s1", part="ep05", variants=[board], takes={})
    scene = SimpleNamespace(part="ep05", sheet="sheet.json",
                            shots=[SimpleNamespace(id=s["id"]) for s in shots])
    board["backgrounds"] = sa.board_backgrounds(sa.board_references(sheet))
    assert [row["shots"] for row in board["backgrounds"]] == [["st1", "st3"], ["st2"]]
    def publish():
        sheet["revision"] = sa.sheet_revision(sheet)
        (folder/scene.sheet).write_text(json.dumps(sheet))
        scene.sha256 = digest(folder/scene.sheet)
        index = dict(numbering="local-v1", scenes=[
            dict(id="s1", part="ep05", count=3, revision=sheet["revision"])])
        (folder/"series.json").write_text(json.dumps(index))

    publish()
    sa.check_sheet(tmp_path, "ep05_s1", scene)
    board["title"] = "Changed"
    (folder/scene.sheet).write_text(json.dumps(sheet))
    scene.sha256 = digest(folder/scene.sheet)
    with pytest.raises(ValueError, match="场次索引或版本"):
        sa.check_sheet(tmp_path, "ep05_s1", scene)
    board["backgrounds"][0]["shots"].append("st2")
    publish()
    with pytest.raises(ValueError, match="本场背景"):
        sa.check_sheet(tmp_path, "ep05_s1", scene)
    shots[0]["references"].append(shots[1]["references"][0])
    with pytest.raises(ValueError, match="多个空间参考"):
        sa.board_references(sheet)
    board["reviewed"] = True
    assert not sa.board_references(sheet)
    board["reviewed"] = False
    sheet["takes"]["past"] = {}
    assert not sa.board_references(sheet)


def link(key, value):
    return dict(id=key, version="1", sha256=value*64)


def scene_data(part, pack="c1", sid="s1"):
    plate, master, blender = link("plate", "a" if part=="ep02" else "9"), link("master","b"), link("inn", "c")
    overhead, blocking = link("overhead","d"), link("blocking","e")
    shot = dict(id="st1", title="卧房", characterPackages={"甲":pack}, speakers=[],
                productionKey=f"{part}_{sid}_st1", actionType="普通", unresolved=[],
                references=[plate,overhead,blocking],
                environment=dict(home="bed", master=master, plate=plate, source=None, method="写实生成",
                    production=dict(camera=dict(name="bed", eye=[0,1,2], target=[1,2,3], lensMm=40, sensorMm=36),
                                    projection=link("projection","f"),generation=link("receipt","3"),
                                    overhead=overhead, blocking=blocking,
                                    markers=[dict(subject="甲", color="#ffaa00", shape="圆形", position=[0,1,2], facing=90)])))
    return dict(part=part, title="入林", sheet=part+"_"+sid+".json", sha256="0"*64,
                stage=dict(instance="inn",blender=blender), shots=[shot])


def episode_data():
    return dict(assetStandard="drama-assets/v2", numbering="local-v1", drama="demo", episode="ep01",
                scenes={"ep02_s1":scene_data("ep02","c2_base"), "ep03_s1":scene_data("ep03","c2_illness")})


def test_same_number_different_parts_and_stale_cast(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from tools import scene_assets as sa
    ep = tmp_path / "ai_videos/demo/episodes/ep01"
    folder = ep / "_internal/scene_shots"
    folder.mkdir(parents=True)
    data = episode_data()
    for scene in data["scenes"].values():
        file = folder / scene["sheet"]
        file.write_text(json.dumps(dict(part=scene["part"],id="s1",shots=[dict(id="st1")])))
        scene["sha256"] = digest(file)
    (folder / "series.json").write_text(json.dumps(dict(numbering="local-v1", scenes=[
        dict(part=scene["part"], id="s1", count=1) for scene in data["scenes"].values()])))
    (ep / FILE).write_text(json.dumps(data))
    monkeypatch.setattr(sa,"registry", lambda owner: SimpleNamespace(environments={}))
    monkeypatch.setattr(sa,"environment_report", lambda *args: {"st1":{"reason":""}})
    shot = dict(characterPackages={"甲":"c2_base"})
    refs = [dict(slot=r["id"], asset=r["id"], assetVersion="1", sha256=r["sha256"], tag="@图片"+str(i))
            for i,r in enumerate(data["scenes"]["ep02_s1"]["shots"][0]["references"],1)]
    groups = [dict(inputs=refs, shots=[shot],promptSpec=dict(shots=[dict(key="s1_st1",dialogue=[],positionReference="@图片3")]))]
    with pytest.raises(ValueError,match="未登记"):
        check_selection(ep,groups)
    shot["part"] = "ep02"
    check_selection(ep,groups)
    shot["part"] = "ep03"
    refs[0]["sha256"] = "9"*64
    with pytest.raises(ValueError,match="角色包"):
        check_selection(ep,groups)
    shot["characterPackages"]["甲"] = "c2_illness"
    check_selection(ep,groups)
    refs[2]["sha256"] = "1"*64
    with pytest.raises(ValueError,match="空间图"):
        check_selection(ep,groups)
    file.write_text("{}")
    with pytest.raises(ValueError,match="分镜变更"):
        check_selection(ep,groups)


def test_local_numbers_reset_and_reject_gaps():
    from tools.scene_assets import EpisodeAssets
    data = episode_data()
    EpisodeAssets.model_validate(data)
    data["scenes"]["ep02_s1"]["shots"][0]["id"] = "st2"
    with pytest.raises(ValueError, match="连续排列"):
        EpisodeAssets.model_validate(data)
    data["scenes"].pop("ep02_s1")
    data["scenes"]["ep02_s2"] = scene_data("ep02",sid="s2")
    with pytest.raises(ValueError, match="连续排列"):
        EpisodeAssets.model_validate(data)


@pytest.mark.parametrize("field",["numbering","assetStandard","stage","productionKey","actionType","environment"])
def test_no_drama_can_omit_required_fields(field):
    from tools.scene_assets import EpisodeAssets
    data = episode_data()
    scene = data["scenes"]["ep02_s1"]
    where = data if field in data else scene if field in scene else scene["shots"][0]
    where.pop(field)
    with pytest.raises(ValueError, match=field):
        EpisodeAssets.model_validate(data)


def test_export_matches_validation_model(tmp_path):
    from pathlib import Path
    from tools import scene_assets

    exported = tmp_path / "schemas"
    scene_assets.export_schemas(exported)
    published = Path(scene_assets.__file__).with_name("schemas")
    for name, model in (
        ("scene-assets", scene_assets.EpisodeAssets),
        ("motion-record", scene_assets.MotionRecord),
        ("plate-receipt", scene_assets.PlateReceipt),
    ):
        filename = f"{name}.schema.json"
        assert json.loads((exported / filename).read_bytes()) == model.model_json_schema()
        assert json.loads((published / filename).read_bytes()) == model.model_json_schema()


@pytest.mark.parametrize("kind", ["普通", "武打", "复杂动作"])
def test_no_raw_background_or_unbound_stage_can_pass(kind):
    from types import SimpleNamespace
    from tools.scene_assets import production_issues
    scene = SimpleNamespace(unit=lambda key: (key, None))
    shot = SimpleNamespace(id="st1", title="室内", actionType=kind, environment=None)
    issues = production_issues(None, scene, shot, None, {}, None)
    assert {"场次实例与 Blender", "本镜写实背景与来源", "俯视与带景几何标识"} <= issues.keys()
    assert ("动作分级与 Unity 预演" in issues) == (kind != "普通")


@pytest.mark.parametrize("defect", [None, "old", "unknown", "start", "outside", "changed", "room", "camera"])
def test_recorded_cut_must_point_to_the_same_instance_and_source(defect):
    from types import SimpleNamespace as N
    from tools.scene_assets import recorded_cues, cue_home, RecordedRoute
    source = "a"*64
    stamp = {"start":20, "outside":44}.get(defect, 28)
    route = RecordedRoute.model_validate(dict(sourceSha256=source, cues=[
        dict(frame=stamp, home="hall", kind="连续跟拍", evidence="楼梯扶栏从灶间门洞进入画面")]))
    sheet = dict(sha="b"*64 if defect=="old" else source,
                 shots=[dict(id="st10" if defect=="unknown" else "st9", start=20, end=44)])
    shot = N(id="st9", environment=N(recordedRoute=route))
    home = N(area="hall", select=lambda state:N(blender="other" if defect=="changed" else "file"))
    reg = N(environments={"hall":home},
            buildings={"yuhang":N(site="yuhang", blender="file", cameras=[] if defect=="camera" else ["hall"])},
            _space_ids={} if defect=="room" else {("yuhang","hall"):"yuhang.hall"})
    def check():
        cues = recorded_cues(shot, sheet)
        return cue_home(reg, N(instance="yuhang", blender="file"), cues[0])[0]
    if defect:
        with pytest.raises(ValueError):
            check()
    else:
        assert check() == "yuhang.hall"

@pytest.mark.parametrize("change", ["absent", "wrong-count", "wrong-numbering", "unqualified"])
def test_gate_requires_complete_current_scene_index(tmp_path, change):
    from tools import scene_assets as sa
    doc = sa.EpisodeAssets.model_validate(episode_data())
    folder = tmp_path / "_internal/scene_shots"
    folder.mkdir(parents=True)
    rows = [dict(part=scene.part, id="s1", count=1) for scene in doc.scenes.values()]
    if change == "wrong-count":
        rows[0]["count"] += 1
    if change == "unqualified":
        del rows[0]["part"]
    if change != "absent":
        index = dict(numbering="unknown" if change == "wrong-numbering" else "local-v1", scenes=rows)
        (folder / "series.json").write_text(json.dumps(index))
    with pytest.raises(ValueError, match="场次目录|本地连续编号"):
        sa.check_coverage(tmp_path, doc)


def test_binding_isolated_by_registered_part_and_scene(tmp_path, monkeypatch):
    from tools import seedance_audit as audit
    ep = tmp_path / "ai_videos/demo/episodes/ep01"
    folder = ep / "_internal/scene_shots"
    folder.mkdir(parents=True)
    data = episode_data()
    (ep / FILE).write_text(json.dumps(data))
    rows = [dict(part=scene["part"], id="s1", count=1) for scene in data["scenes"].values()]
    (folder / "series.json").write_text(json.dumps(dict(numbering="local-v1", scenes=rows)))
    source = ep / "previews/v1/preview.json"
    source.parent.mkdir(parents=True)
    reviews = ep / "_internal/scene_reviews"
    for key in ("s1", "ep02_s1", "ep03_s1"):
        (reviews / key).mkdir(parents=True)
        (reviews / key / "shot_inputs.json").write_text("invalid")
    binding = reviews / "ep02_s1/shot_inputs.json"
    expected = audit.checks([""] * len(audit.LABELS))
    checked = []

    def inspect_scene(root, episode, key, doc):
        checked.append(key)
        return dict(validation=expected)

    def check(parts=("ep02",), chapters=("s1",)):
        payload = dict(items=[dict(chapter=c) for c in chapters],
                       seedance=dict(groups=[dict(shots=[dict(part=p)]) for p in parts]))
        source.write_text(json.dumps(payload))
        return audit.audit_binding(tmp_path, ep, source)

    monkeypatch.setattr(audit, "audit_scene", inspect_scene)
    binding.write_text(json.dumps(dict(source="previews/other.json")))
    assert all(row["status"] == "failed" for row in check())
    binding.write_text(json.dumps(dict(source=source.relative_to(tmp_path).as_posix())))
    assert check() == expected
    for result in (check(("ep03",)), check(("ep04",)), check(("ep02", "ep03")),
                   check(chapters=("s1", "s2")), check(()), check(chapters=())):
        assert all(row["status"] == "failed" for row in result)
    assert checked == ["ep02_s1"]
