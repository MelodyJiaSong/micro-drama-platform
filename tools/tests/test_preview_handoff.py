"""独立的小样本验证交付检查，不读任何剧或外部媒体。"""
import pytest
from tools import preview_handoff as handoff


def test_frozen_appearance_is_not_another_layout(tmp_path):
    """更名、重新计算上传摘要、互换两种图，均不能替换指定的原图。"""
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    art = Image.new("RGB", (16, 8), "#815830")
    art.putpixel((6, 2), (210, 157, 71))
    art.save(tmp_path / "chosen.png")
    info = PngInfo()
    info.add_text("comment", "other encoding")
    art.save(tmp_path / "upload.png", pnginfo=info)
    geo = Image.new("RGB", art.size, "#815830")
    geo.save(tmp_path / "camera.png")
    contract = dict(path="chosen.png", sha256=handoff.digest(tmp_path / "chosen.png"), tag="@图片1")
    first = dict(role="场景外观", kind="image", tag="@图片1", path="upload.png")
    second = dict(role="机位位置图", kind="image", tag="@图片2", path="camera.png")
    group = dict(id="A", prefix="@图片1 看材质，@图片2 看位置", inputs=[first, second])
    handoff.check_appearance(group, contract, tmp_path.joinpath)
    geo.save(tmp_path / "upload.png")
    first["sha256"] = handoff.digest(tmp_path / "upload.png")
    with pytest.raises(ValueError, match="定稿图像不一致"):
        handoff.check_appearance(group, contract, tmp_path.joinpath)
    art.save(tmp_path / "camera.png")
    with pytest.raises(ValueError, match="定稿图像不一致"):
        handoff.check_appearance(group, contract, tmp_path.joinpath)
    group["inputs"] = [second]
    with pytest.raises(ValueError, match="缺少指定"):
        handoff.check_appearance(group, contract, tmp_path.joinpath)


def test_export_cannot_drop_episode_approval(tmp_path):
    ep = tmp_path / "episodes" / "ep02"
    path = ep / "previews" / "sample" / "_internal" / "calibration.json"
    path.parent.mkdir(parents=True)
    cal = dict(layoutSha256="b" * 64, shots=[dict(shot="S")])
    assert handoff.appearance_approvals(path, cal, "A") is None
    registry = ep / "_internal" / "appearance" / ("b" * 64 + ".json")
    registry.parent.mkdir(parents=True)
    registry.write_bytes(b'{"S":{"tag":"image1"}}')
    with pytest.raises(ValueError, match="本集已锁定"):
        handoff.appearance_approvals(path, cal, "A")
    sidecar = path.with_name("appearance.json")
    sidecar.write_bytes(b'{"S":{"tag":"image2"}}')
    cal["appearanceSha256"] = handoff.digest(sidecar)
    with pytest.raises(ValueError, match="本集已锁定"):
        handoff.appearance_approvals(path, cal, "A")
    sidecar.write_bytes(registry.read_bytes())
    cal["appearanceSha256"] = handoff.digest(sidecar)
    assert handoff.appearance_approvals(path, cal, "A")["S"]["tag"] == "image1"


@pytest.fixture
def preview(tmp_path, monkeypatch):
    def write(name, payload):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(payload)
        return handoff.digest(path)

    cut = write("cut.mp4", b"cut")
    write("board.jpg", b"board")
    ref = write("g/upload/set.jpg", b"set")
    prompt = write("g/prompt.txt", "@图片1\n走近\n停下\n无字幕".encode())
    tracks = [{"codec_type": kind, "duration": "3"} for kind in ("video", "audio")]
    monkeypatch.setattr(handoff, "probe", lambda _: {"format": {"duration": "3"}, "streams": tracks})
    data = {
        "sha256": cut, "video": "cut.mp4", "duration": 3, "chapters": [{"id": "s1"}],
        "items": [
            dict(t=0, end=1, chapter="s1", shot="st1", image="board.jpg", referenceUse="review-only"),
            dict(t=1, end=3, chapter="s1", shot="st2"),
        ],
        "seedance": {"model": "test", "cutSha256": cut, "format": "16:9", "groups": [{
            "id": "g", "title": "停步", "seconds": 3, "prefix": "@图片1", "suffix": "无字幕",
            "shots": [dict(item=1, text="走近"), dict(item=2, text="停下")],
            "promptPath": "g/prompt.txt", "promptSha256": prompt,
            "inputs": [dict(name="街道", role="布景", tag="@图片1", kind="image",
                            path="g/upload/set.jpg", bytes=3, sha256=ref)],
        }]},
    }
    return data, tracks


def test_intact(preview, tmp_path):
    assert "2 镜" in handoff.check(preview[0], tmp_path)


@pytest.mark.parametrize("issue,error", [
    ("stale", "版本不符"), ("gap", "缺漏"), ("repeat", "重复"), ("prompt", "拟提交原文"),
    ("board", "仅供审看"), ("extra", "清单不一致"), ("audio", "audio"),
    ("input", "文件已变化"), ("timing", "时间断开"), ("empty", "未提供原件"),
])
def test_block_incomplete(preview, tmp_path, issue, error):
    data, tracks = preview
    plan = data["seedance"]
    g = plan["groups"][0]
    if issue == "stale":
        plan["cutSha256"] = "old"
    elif issue == "gap":
        g["shots"].pop()
    elif issue == "repeat":
        g["shots"][1]["item"] = 1
    elif issue == "prompt":
        g["suffix"] = "有字幕"
    elif issue == "board":
        # 即便改名并重算散列，审看图也不能冒充独立的上传原件。
        target = tmp_path / "g/upload/set.jpg"
        target.write_bytes((tmp_path / "board.jpg").read_bytes())
        g["inputs"][0].update(bytes=target.stat().st_size, sha256=handoff.digest(target))
    elif issue == "extra":
        (tmp_path / "g/upload/stray.jpg").write_bytes(b"stray")
    elif issue == "audio":
        tracks.pop()
    elif issue == "input":
        (tmp_path / "g/upload/set.jpg").write_bytes(b"alt")
    elif issue == "timing":
        data["items"][1]["t"] += .5
    elif issue == "empty":
        g["inputs"].clear()
    with pytest.raises(ValueError, match=error):
        handoff.check(data, tmp_path)


def test_group_needs_every_position(preview, tmp_path):
    data, _ = preview
    with pytest.raises(ValueError, match="场地"):
        handoff.check(data, tmp_path, spatial=True)


@pytest.mark.parametrize("issue", ["ok", "missing", "reuse", "prefix", "art", "changed", "layout",
                                    "move", "video", "overlap", "short", "no_reason"])
def test_positions(preview, tmp_path, issue):
    from PIL import Image
    data, _ = preview
    g = data["seedance"]["groups"][0]
    layout = tmp_path / "set.blend"
    layout.write_bytes(b"set")
    v = issue in ("video", "overlap", "short", "no_reason")
    g["space"] = dict(place="院", mode="video" if v else "image", why="" if issue == "no_reason" else "交叉",
                      layout="set.blend", sha256="" if issue == "layout" else handoff.digest(layout))
    g["inputs"] = []
    for j, shot in enumerate(g["shots"]):
        tag = "@视频1" if v else "@图片" + str(j+1)
        if not j or not v:
            path = tmp_path / f"{j}.png"
            Image.new("RGB", (10, 10), "red" if not j or issue == "reuse" else "blue").save(path)
            g["inputs"].append(dict(tag=tag, kind=g["space"]["mode"], path=path.name, sha256=handoff.digest(path),
                                    role="白模视频" if v else "美术" if issue == "art" else "位置图"))
        stage = dict(view=tag, positions="右", contacts={"甲": "柱"})
        if j and issue in ("changed", "move"):
            stage["contacts"]["甲"] = "free"
            if issue == "move":
                stage["changes"] = {"甲": "站起"}
        stage["range"] = [0 if issue == "overlap" else j, j + (3 if issue == "short" else 1)]
        if not j or issue != "missing":
            shot["staging"] = stage
        shot["text"] = ("@图片10" if issue == "prefix" else tag) + "右站起"
    if issue in ("ok", "move", "video"):
        handoff.check_spatial([g], lambda name: tmp_path / name)
    else:
        with pytest.raises(ValueError):
            handoff.check_spatial([g], lambda name: tmp_path / name)


def test_drama_preview_refuses_multiple_shots_in_one_group(preview, tmp_path):
    data, _ = preview
    group = data["seedance"]["groups"][0]
    assert len(group["shots"]) > 1
    with pytest.raises(ValueError):
        handoff.check(data, tmp_path, require_schema=True)


@pytest.mark.parametrize("side,expected", [("before", False), ("after", True)])
def test_tc0052_on_production_validator(side, expected):
    from tools.support_contact import check
    assert check(handoff.ROOT / "ai_videos/_internal/eval_cases/support-contact" / side) is expected


def test_audio_review_must_display_the_actual_position(preview, tmp_path):
    from PIL import Image
    data, _ = preview
    data["audio"] = data.pop("video")
    layout = tmp_path / "inn.blend"
    layout.write_bytes(b"inn")
    g = data["seedance"]["groups"][0]
    g["space"] = dict(mode="image", place="门", layout=layout.name, sha256=handoff.digest(layout))
    g["inputs"] = []
    for i, shot in enumerate(g["shots"], 1):
        path = tmp_path / "g/upload" / ("set.jpg" if i == 1 else "return.jpg")
        Image.new("RGB", (12, 12), (i*80, 40, 40)).save(path)
        tag = f"@图片{i}"
        ref = dict(tag=tag, name="站位", role="位置图", kind="image", path=path.relative_to(tmp_path).as_posix(),
                   sha256=handoff.digest(path), bytes=path.stat().st_size)
        g["inputs"].append(ref)
        data["items"][i-1].update(referenceUse="position", image=ref["path"])
        shot.update(text=tag+"靠右", staging=dict(view=tag, positions="靠右", contacts={"甲": "柱"}))
    master = tmp_path / "g/upload/site.png"
    Image.new("RGB", (12, 12), "gray").save(master)
    g["inputs"].append(dict(tag="@图片3", name="入口", role="场景主图", kind="image",
                            path="g/upload/site.png", sha256=handoff.digest(master), bytes=master.stat().st_size))
    g["space"]["master"] = dict(tag="@图片3", layoutSha256=handoff.digest(layout), anchors=["柱"],
                                 view="入口", views={"入口": handoff.digest(master)})
    g["prefix"] = "场景主图 @图片3"
    txt = tmp_path / g["promptPath"]
    txt.write_bytes("\n".join([g["prefix"], *(x["text"] for x in g["shots"]), g["suffix"]]).encode())
    g["promptSha256"] = handoff.digest(txt)
    handoff.check(data, tmp_path)
    data["items"][1]["image"] = data["items"][0]["image"]
    with pytest.raises(ValueError, match="审看与拟提交"):
        handoff.check(data, tmp_path)


@pytest.mark.parametrize("ink,explanation,ok", [
    ("black", "位置图只表示人物和物件的大致位置", True),
    ("black", "复刻图中造型", False),
    ("blue", "位置图只表示人物位置", False),
    ("white", "位置图只表示人物位置", False),
])
def test_position_only_diagram(preview, tmp_path, ink, explanation, ok):
    from PIL import Image
    group = preview[0]["seedance"]["groups"][0]
    layout = tmp_path / "room.blend"
    layout.write_bytes(b"room")
    group["space"] = dict(place="门口", layout=layout.name, sha256=handoff.digest(layout),
                          mode="image", purpose="positions-only")
    group["prefix"] = explanation
    path = tmp_path / "map.png"
    diagram = Image.new("RGB", (16, 16), "white")
    diagram.paste(ink, (1, 1, 4, 4))
    diagram.save(path)
    group["inputs"][0].update(path=path.name, sha256=handoff.digest(path), role="位置图，只取位置")
    stage = dict(view="@图片1", positions="右侧", contacts={})
    group["shots"] = [dict(item=1, text="@图片1 右侧", staging=stage)]
    if ok:
        handoff.check_spatial([group], lambda name: tmp_path / name)
    else:
        with pytest.raises(ValueError, match="位置图"):
            handoff.check_spatial([group], lambda name: tmp_path / name)


@pytest.mark.parametrize("fault,match", [
    (None, ""), ("pose", "承接"), ("swap", "机位原图"), ("camera", "机位错配"),
    ("asset", "布景"), ("motion", "表演依据"), ("extra", "混入"),
    ("grouped", "独立"), ("support", "支撑"), ("stale", "工程版本"),
    ("truncated", "未逐镜覆盖"), ("remap", "时间线"),
])
def test_camera_export_across_cuts(tmp_path, fault, match):
    import json
    rows, groups, items = [], [], []
    for i in (1, 2):
        key = f"s3_st{i}"
        items.append(dict(key=key, shot=f"st{i}"))
        rows.append(dict(shot=key, index=i, camera=f"cam{i}", eye=[i, -3, 1], target=[0, 0, 1], lens=40,
                         enter={"actor": 1}, view={"actor": 1}, exit={"actor": 1}, event="",
                         imageSha256=f"img{i}", fixed="geometry", contacts={"actor": "pillar"}))
        stage = dict(key=key, camera=f"cam{i}", contacts={"actor": "pillar"}, view="@图片1")
        groups.append(dict(id=key, space=dict(place="hall", purpose="camera-view", mode="image",
                                               sha256="layout", calibration="scene.json"),
                           shots=[dict(item=i, staging=stage)],
                           inputs=[dict(tag="@图片1", kind="image", sha256=f"img{i}", role="机位位置图")]))
    if fault == "pose":
        rows[1]["enter"] = {"actor": 2}
    elif fault == "swap":
        groups[1]["inputs"][0]["sha256"] = "img1"
    elif fault == "camera":
        rows[1]["camera"] = "cam1"
    elif fault == "asset":
        rows[1]["fixed"] = "shifted"
    elif fault == "motion":
        rows[1]["view"] = {"actor": 3}
    elif fault == "extra":
        groups[1]["inputs"].append(groups[0]["inputs"][0])
    elif fault == "grouped":
        groups[0]["shots"].extend(groups[1]["shots"])
    elif fault == "support":
        rows[1]["contacts"]["actor"] = "door"
    elif fault == "stale":
        groups[0]["space"]["sha256"] = "other"
    elif fault == "truncated":
        groups.pop()
    elif fault == "remap":
        items.reverse()
    f = tmp_path / "scene.json"
    f.write_text(json.dumps(dict(shots=rows, geometry="geometry", layoutSha256="layout")), encoding="utf-8")
    for group in groups:
        group["space"]["calibrationSha256"] = handoff.digest(f)
    if fault:
        with pytest.raises(ValueError, match=match):
            handoff.check_camera_groups(groups, lambda path: tmp_path / path, items)
    else:
        handoff.check_camera_groups(groups, lambda path: tmp_path / path, items)


@pytest.mark.parametrize("fault,match", [
    (None, ""), ("swap", "同一机位"), ("repeat", "复用了"), ("overview", "内部校准"),
    ("changed", "广角总览"), ("missing", "广角总览"), ("anchors", "固定物"),
])
def test_camera_specific_backgrounds(tmp_path, fault, match):
    import json

    path = tmp_path / "wide.png"
    path.write_bytes(b"wide")
    wide = handoff.digest(path)
    export = dict(geometry="stage", layoutSha256="layout", anchors=["door"],
                  wide=dict(camera="overview", sha256=wide), shots=[])
    views = {"side": "bg1", "front": "bg2"}
    if fault == "repeat":
        views["front"] = views["side"]
    groups = []
    for i, (camera, bg) in enumerate(views.items(), 1):
        export["shots"].append(dict(index=i, shot=camera, camera=camera, fixed="stage",
                                    eye=[i, -4, 1], target=[0, 0, 1], lens=38, enter={}, view={},
                                    exit={}, contacts={}, imageSha256=f"view{i}", backgroundSha256=bg))
        master = dict(tag="@图片2", view=camera, views=views, anchors=["door"], wide=dict(path=path.name))
        space = dict(place="hall", calibration="cal.json", sha256="layout", mode="image",
                     purpose="camera-view", master=master)
        stage = dict(key=camera, camera=camera, view="@图片1", contacts={})
        inputs = [dict(tag="@图片1", sha256=f"view{i}", kind="image", role="机位位置图"),
                  dict(tag="@图片2", sha256=bg, kind="image", role="场景主图")]
        groups.append(dict(id=camera, space=space, shots=[dict(item=i, staging=stage)], inputs=inputs))
    if fault == "swap":
        master["view"] = "side"
        inputs[1]["sha256"] = "bg1"
    elif fault == "overview":
        inputs.append(dict(tag="@图片3", sha256=wide, kind="image", role="场景美术"))
    elif fault == "changed":
        path.write_bytes(b"changed")
    elif fault == "missing":
        del master["wide"]
    elif fault == "anchors":
        master["anchors"] = ["wall"]
    f = tmp_path / "cal.json"
    f.write_text(json.dumps(export), encoding="utf8")
    for group in groups:
        group["space"]["calibrationSha256"] = handoff.digest(f)
    if fault:
        with pytest.raises(ValueError, match=match):
            handoff.check_camera_groups(groups, lambda p: tmp_path / p)
    else:
        handoff.check_camera_groups(groups, lambda p: tmp_path / p)


@pytest.mark.parametrize("change", [
    "ok", "two_views", "no_master", "wrong_tag", "not_in_prompt", "wrong_version",
    "other_set", "wrong_view", "anchor_drift", "missing_file", "same_as_position",
])
def test_shared_scene_master_is_distinct_from_each_camera(tmp_path, change):
    from PIL import Image
    from copy import deepcopy

    def ref(name, colour, role, tag):
        p = tmp_path / name
        Image.new("RGB", (12, 8), colour).save(p)
        return dict(tag=tag, kind="image", role=role, path=name, sha256=handoff.digest(p))

    master = ref("front.png", "red", "场景主图", "@图片2")
    back = ref("side.png", "blue", "场景主图", "@图片2")
    views = {"正": master["sha256"], "侧": back["sha256"]}
    groups = []
    for i in range(2):
        shot = ref(f"{i}.png", "gray" if i else "black", "位置图", "@图片1")
        binding = dict(tag="@图片2", layoutSha256="layout", anchors=["wall", "bench"],
                       views=views.copy(), view="正")
        groups.append(dict(id=str(i), prefix="场景主图 @图片2",
                           space=dict(place="station", sha256="layout", master=binding),
                           inputs=[shot, deepcopy(master)], shots=[dict(staging=dict(view="@图片1"))]))
    g = groups[1]
    m = g["space"]["master"]
    if change == "two_views":
        g["inputs"][1] = back
        m["view"] = "侧"
    elif change == "no_master":
        g["space"].pop("master")
        g["inputs"].pop()
    elif change == "wrong_tag":
        m["tag"] = "@图片1"
    elif change == "not_in_prompt":
        g["prefix"] = "@图片20"
    elif change == "wrong_version":
        m["layoutSha256"] = "another"
    elif change == "other_set":
        m["views"].pop("侧")
    elif change == "wrong_view":
        m["view"] = "侧"
    elif change == "anchor_drift":
        m["anchors"].remove("wall")
    elif change == "missing_file":
        g["inputs"].pop()
    elif change == "same_as_position":
        groups[0]["inputs"][0]["sha256"] = master["sha256"]
    if change in ("ok", "two_views"):
        handoff.check_scene_masters(groups, lambda name: tmp_path / name)
    else:
        with pytest.raises(ValueError, match="主图"):
            handoff.check_scene_masters(groups, lambda name: tmp_path / name)

