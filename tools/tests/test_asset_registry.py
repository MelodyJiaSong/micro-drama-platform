"""同一人物的多个造型必须按镜显式选择，不能把其他包的声样混进来。"""
import pytest

from tools.asset_registry import CATALOG, Registry, _check_references, check_pointers, digest, registry


def test_published_assets_and_spaces_match_runtime_models():
    import json
    from pathlib import Path
    from tools.asset_registry import SpatialCatalog
    from tools.environment_review import Study

    base = Path(__file__).resolve().parents[1] / "schemas"
    for name, model in (("drama-assets", Registry), ("environment-spaces", SpatialCatalog),
                        ("environment-review", Study)):
        published = json.loads((base / f"{name}.schema.json").read_bytes())
        assert published == {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            **model.model_json_schema(),
        }, name


def test_costume_and_age_pointers(tmp_path):
    root = tmp_path
    owner = root / "ai_videos/demo"
    catalog = owner / CATALOG
    catalog.parent.mkdir(parents=True)
    assets, packages, groups = [], [], []
    for version in ("young", "old"):
        pid = "c1_" + version
        links, refs = {}, []
        for slot in ("portrait", "views", "expressions", "card", "voice"):
            key = pid + "_" + slot
            audio = slot == "voice"
            path = owner / (key + (".mp3" if audio else ".png"))
            path.write_bytes(key.encode())
            link = dict(id=key, version=version, sha256=digest(path))
            asset = dict(**link, subject="c1", category="角色", title="甲", character="甲",
                         path=path.relative_to(root).as_posix(), slot=slot, status="current",
                         variant=version, kind="audio" if audio else "image",
                         sources=list(links.values()) if slot == "card" else [])
            links[slot] = link
            assets.append(asset)
            if slot in ("voice", "card"):
                refs.append(dict(asset=key, assetVersion=version, **{
                    k: asset[k] for k in ("path", "character", "sha256", "kind", "slot")}))
        packages.append(dict(id=pid, version=version, characterId="c1", character="甲",
                             stage=version, costume="灰衣", **links,
                             angles=["正面", "侧面", "背面"], emotions=["开心", "悲伤", "愤怒"],
                             status="current"))
        groups.append(dict(id=version, inputs=refs, shots=[dict(characterPackages={"甲":pid})],
                           promptSpec=dict(shots=[dict(actors=[dict(name="甲")], dialogue=[dict(speaker="甲")])])))
    with pytest.raises(ValueError, match="schemaVersion"):
        Registry(schemaVersion="drama-assets/v1", drama="demo", assets=assets, packages=packages)
    partial = {k: v for k, v in packages[0].items() if k not in {"portrait", "views", "expressions", "angles", "emotions"}}
    with pytest.raises(ValueError, match="portrait"):
        Registry(schemaVersion="drama-assets/v2", drama="demo", assets=assets, packages=[partial])
    reg = Registry(schemaVersion="drama-assets/v2", drama="demo", assets=assets, packages=packages)
    catalog.write_text(reg.model_dump_json(), "utf8")
    assert _check_references(root, registry(owner), groups)
    voice = groups[0]["inputs"].pop()
    groups[0]["inputs"].append(groups[1]["inputs"][1])
    with pytest.raises(ValueError, match="选包"):
        _check_references(root, registry(owner), groups)
    groups[0]["inputs"].pop()
    groups[0]["promptSpec"]["shots"][0]["dialogue"] = []
    assert _check_references(root, registry(owner), groups)
    (root / voice["path"]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="摘要变化"):
        _check_references(root, registry(owner), groups)
    groups[0]["shots"][0]["characterPackages"] = {}
    with pytest.raises(ValueError, match="角色包缺失"):
        _check_references(root, registry(owner), groups)



@pytest.mark.parametrize("error", ["screenshot", "instance", "other_base", "bare", "other_view", "no_basis",
                                   "lens_valid", "lens_stale", "lens_unknown", "lens_area", "lens_state", "lens_dup", "lens_foreign",
                                   "state_valid", "state_stale", "state_flipped", "state_missing", "state_blend",
                                   "state_mixed", "state_unpinned", "state_self", "state_duplicate", "state_orphan"])
def test_photo_revisions_keep_a_single_audited_front(error):
    from tools.asset_registry import VIEWS
    assets = []

    def add(key, view=None, refs=(), basis=None, kind="image", suffix="png"):
        i = len(assets) + 1
        link = dict(id=key, version="1", sha256=f"{i:064x}")
        row = dict(**link, kind=kind, category="背景", status="source", slot="alternate",
                   path=f"ai_videos/demo/{key}.{suffix}", subject="hall" if view else "inn",
                   title=key, sources=list(refs))
        if view:
            row["photo"] = dict(provider="codex_imagegen", operation="image_gen", requestId=f"{i:032x}",
                                instance="inn", view=view, width=1600, height=900, basis=basis)
        assets.append(row)
        return link

    base = add("initial", "正向")
    old = add("old", "反向", [base])
    side = add("side", "侧向", [base])
    front = add("front", "正向", [side, base], base)
    reverse = add("reverse", "反向", [old, side, front], base)
    wide = add("wide", "广角空间总览", [base])
    plan = add("plan", "俯视布局", [base])
    project = add("project", refs=[front], kind="geometry", suffix="blend")
    layout = add("layout", refs=[project], kind="plan", suffix="json")
    building = dict(title="客栈", site="inn", scene="客栈", state="日常", cameras={"hall":"door"},
                    blender=project, layout=layout)
    state = dict(area="hall", areaTitle="大堂", instance="inn", layout=layout, deck="sets", card="hall",
                 title="大堂", master=front, views=dict(zip(VIEWS, (front, reverse, side, wide, plan))),
                 materials=["杉木"], anchors=["门"], simulation="粗模", blender=project, limitations="未验收",
                 status="pending")
    data = dict(schemaVersion="drama-assets/v2", drama="demo", assets=assets, packages=[],
                buildings={"inn":building}, environments={"hall":state})
    Registry.model_validate(data)
    if error.startswith("lens_"):
        building["cameras"]["counter"] = "detail"
        index = len(assets)
        camera = add("newcam", "正向", [front])
        source = assets[-1]
        source["photo"]["cameraSource"] = front
        refined = add("newfront", "正向", [camera], camera)
        cameras = {"正向": refined}
        for i, name in enumerate(VIEWS[1:]):
            cameras[name] = add("detail"+str(i), name, [refined], camera)
        for q in assets[index:]:
            q["subject"] = "counter"
        assets[7]["sources"].append(refined)
        data["environments"]["counter"] = dict(state, card="counter", views=cameras, master=refined)
        Registry.model_validate(data)
        if error == "lens_valid":
            return
        if error == "lens_stale":
            source["sources"] = [base]
            source["photo"]["cameraSource"] = base
        if error == "lens_unknown":
            source["photo"].pop("cameraSource")
        if error == "lens_area":
            data["environments"]["counter"].update(area="kitchen", areaTitle="厨房")
        if error == "lens_state":
            source["photo"]["stateSource"] = front
        if error == "lens_dup":
            source["photo"]["requestId"] = assets[3]["photo"]["requestId"]
        if error == "lens_foreign":
            source["sources"].append(side)
        with pytest.raises(ValueError):
            Registry.model_validate(data)
        return
    if error.startswith("state_"):
        after = add("afront", "正向", [front])
        after_views = {"正向": after}
        assets[-1]["photo"].update(instance="after", stateSource=front)
        for angle, ref in list(state["views"].items())[1:]:
            after_views[angle] = add("derived"+str(len(assets)), angle, [ref, after], after)
            assets[-1]["photo"].update(instance="after", stateSource=ref)
        leaf = assets[-1]
        project2 = add("second", refs=[after], kind="geometry", suffix="blend")
        assets[-1]["subject"] = "after"
        layout2 = add("plan2", refs=[project2], kind="plan", suffix="json")
        assets[-1]["subject"] = "after"
        data["buildings"]["after"] = dict(building, blender=project2, layout=layout2, state="事后")
        state["variants"] = {"after": dict({k: v for k, v in state.items() if k not in {"area", "areaTitle"}},
                                           blender=project2, layout=layout2, instance="after", master=after, views=after_views)}
        Registry.model_validate(data)
        if error == "state_valid":
            return
        if error == "state_stale":
            state["views"]["俯视布局"] = add("substitute", "俯视布局", [base])
        elif error == "state_flipped":
            leaf["sources"][0] = leaf["photo"]["stateSource"] = side
        elif error == "state_missing":
            leaf["sources"].pop(0)
        elif error == "state_blend":
            leaf["sources"][0] = leaf["photo"]["stateSource"] = project
        elif error == "state_mixed":
            leaf["sources"].append(base)
        elif error == "state_unpinned":
            leaf["photo"].pop("stateSource")
        elif error == "state_self":
            leaf["sources"][0] = leaf["photo"]["stateSource"] = after
        elif error == "state_duplicate":
            leaf["photo"]["requestId"] = assets[6]["photo"]["requestId"]
        elif error == "state_orphan":
            leaf["sources"].pop()
        with pytest.raises(ValueError):
            Registry.model_validate(data)
        return
    if error == "screenshot":
        assets[1].pop("photo")
    elif error == "instance":
        assets[1]["photo"]["instance"] = "other"
    elif error == "other_base":
        assets[1]["sources"] = [add("second", "正向")]
    elif error == "bare":
        assets[3]["sources"] = []
    elif error == "other_view":
        assets[0]["photo"]["view"] = "反向"
    elif error == "no_basis":
        assets[4]["photo"].pop("basis")
    with pytest.raises(ValueError):
        Registry.model_validate(data)


def test_environment_requires_distinct_views_and_an_assessed_simulation():
    from tools.asset_registry import Environment

    def link(i):
        return dict(id=f"plate{i}",version="1",sha256=str(i)*64)

    data = dict(area="hall",areaTitle="前殿",instance="moon",layout=link(6),deck="moon",card="hall",title="前殿",master=link(1),views={"正向":link(1)},
                materials=["青石"],anchors=["供案"],simulation="待建",blender=None,
                limitations="未测量",status="pending")
    with pytest.raises(ValueError,match="blender"):
        Environment.model_validate(data)
    data.update(blender=link(7),simulation="粗模")
    data.update(status="current")
    with pytest.raises(ValueError,match="views"):
        Environment.model_validate(data)
    data["views"].update({"反向":link(2),"侧向":link(3),"广角空间总览":link(4),"俯视布局":link(5)})
    with pytest.raises(ValueError,match="未校准"):
        Environment.model_validate(data)
    data.update(status="pending")
    assert "Blender 空间校准" in Environment.model_validate(data).gaps()
    with pytest.raises(ValueError,match="areaTitle"):
        Environment.model_validate({k:v for k,v in data.items() if k!="areaTitle"})
    after = {**data,"instance":"moon_after"}
    for key in ("area","areaTitle"):
        after.pop(key)
    with pytest.raises(ValueError,match="独立 Blender"):
        Environment.model_validate({**data,"variants":{"moon_after":after}})
    after["blender"] = link(8)
    assert Environment.model_validate({**data,"variants":{"moon_after":after}}).select("moon_after").blender.id=="plate8"
    data["views"]["侧向"]=link(2)
    with pytest.raises(ValueError,match="重复"):
        Environment.model_validate(data)


def test_package_metadata_requires_three_distinct_views_and_expressions():
    from tools.asset_registry import CharacterPackage
    data = dict(id="c1_v1",characterId="c1",version="v1",character="甲",stage="成年",costume="白袍",
                status="current",angles=["正面","侧面","背面"],emotions=["开心","悲伤","愤怒"])
    for i,slot in enumerate(("portrait","card","views","expressions","voice")):
        data[slot] = dict(id=slot,version="v1",sha256=str(i)*64)
    CharacterPackage.model_validate(data)
    data["angles"][1]="正面"
    with pytest.raises(ValueError,match="重复"):
        CharacterPackage.model_validate(data)
    del data["views"]
    with pytest.raises(ValueError,match="views"):
        CharacterPackage.model_validate(data)


def test_spatial_parent_and_passage_integrity():
    from tools.asset_registry import SpatialCatalog
    from types import SimpleNamespace
    empty=SimpleNamespace(assets=[],buildings={},environments={})
    def space(title,parent=None,x=0.,size=1.):
        return dict(parent=parent,title=title,kind="建筑",area=None,site=None,
                    placement=dict(origin=[x,0.,0.],size=[size]*3,yaw=0.))
    nodes={"world":space("世界",size=10.),"a":space("一","world"),"b":space("二","a")}
    data=dict(schemaVersion="environment-spaces/v1",drama="demo",units="m",nodes=nodes,passages=[])
    assert SpatialCatalog.model_validate(data).validate_assets(empty)=={}
    nodes["a"]["parent"]="b"
    with pytest.raises(ValueError,match="成环"):
        SpatialCatalog.model_validate(data)
    nodes["a"]["parent"]="world"
    nodes["b"]["placement"]["origin"][0]=2.
    with pytest.raises(ValueError,match="越界"):
        SpatialCatalog.model_validate(data).validate_assets(empty)
    nodes["b"]["placement"]["origin"][0]=0.
    data["passages"]=[dict(start="a",end="outside",kind="门",startPoint=None,endPoint=None,
                            width=None,height=None,evidence=None)]
    with pytest.raises(ValueError,match="端点"):
        SpatialCatalog.model_validate(data).validate_assets(empty)


def test_spatial_missing_state_and_unattached_room():
    from tools.asset_registry import SpatialCatalog
    from types import SimpleNamespace
    reg=SimpleNamespace(assets=[],buildings={"inn":SimpleNamespace(site="inn")},
                        environments={"bed":SimpleNamespace(instance="inn",area="bed",areaTitle="卧房")})
    space=dict(parent=None,title="客栈",kind="建筑",site="inn",area=None,placement=None)
    tree=SpatialCatalog.model_validate(dict(schemaVersion="environment-spaces/v1",drama="demo",
                                           units="m",nodes={"inn":space},passages=[]))
    with pytest.raises(ValueError,match="实例不完整"):
        tree.validate_assets(reg)

@pytest.mark.parametrize("name", ["demo", "xianjian_retake", "other"])
def test_omitting_workflow_or_scene_selection_cannot_switch_to_looser_checks(tmp_path, name):
    owner = tmp_path / "ai_videos" / name
    ep = owner / "episodes/ep01"
    ep.mkdir(parents=True)
    group = dict(inputs=[], shots=[{}], promptSpec={"mode":"textOnly"})
    for source in (None, ep, tmp_path / "another/episodes/ep01"):
        with pytest.raises(ValueError, match="逐场环境实例"):
            check_pointers(tmp_path, owner, [group], episode=source)
    (ep / "_internal").mkdir()
    (ep / "_internal/scene_assets.json").write_text("{}")
    with pytest.raises(ValueError, match="禁止无环境"):
        check_pointers(tmp_path, owner, [group], episode=ep)
