"""The PAL98 gate must fail closed when geometry, evidence or the review changes."""
import hashlib
import json
import math
from types import SimpleNamespace
from typing import get_args
from uuid import uuid4

import pytest
from pydantic import BaseModel, ValidationError

from tools import environment_review as er


@pytest.mark.parametrize("defect", [
    None, "old_layout", "stale", "wrong_side", "misaligned", "duplicate", "swapped",
    "angle", "clash", "unlit", "gap", "step", "missing", "shifted", "distance",
])
def test_hatch_uses_same_projection_with_visible_separation(defect):
    details = {n: SimpleNamespace(path="inspection/slot_yuhang/"+n+".jpg", sha256=n)
               for n in er.HATCH_VIEWS}
    study = SimpleNamespace(instance="yuhang", project="a", layout="b", details=details)
    views = {n: dict(angle=min(44*i, 88), actor=i-3 if i > 2 else None,
                     camera=[6.8, 5.098, 5.94], axis=[0, 0, -1], width=3.4,
                     plate=[2.3045, 3.1955], index=19.75, separation=.0545)
             for i, n in enumerate(er.HATCH_STATES)}
    poses = [["rising", 2.767, 5.642, -1.178, 2.356], ["turn", 2.747, 5.608, -.903, 4.712],
             ["clear", 2.779, 4.749, .003, 4.712]]
    tests = [dict(phase=row[0], vertices=1304, contact=[], visible=[[.32, .08], [.68, .88]]) for row in poses]
    report = dict(site="yuhang", project="a", layout="b", views=views, poses=poses, tests=tests,
                  origin=[5, -.5, 3.6], bed=[.19, 2.25], legs=[.205, 2.235], stem=[2.338, 2.452],
                  hole=[2.3, 3.2])
    if not defect:
        assert er.check_hatch_views(study, report) == dict(floorGapMm=50, panelGapMm=54.5,
                                                         hatchViews=8, hatchPoses=3)
        return
    if defect == "old_layout":
        report["layout"] = "old"
    elif defect == "stale":
        report["project"] = "old"
    elif defect == "wrong_side":
        views["turn"]["axis"] = [0, 0, 1]
    elif defect == "misaligned":
        views["raised"]["camera"][1] += .15
    elif defect == "duplicate":
        details["slot_raised"].sha256 = "slot_shut"
    elif defect == "swapped":
        tests.reverse()
    elif defect == "angle":
        views["half"]["angle"] = 0
    elif defect == "clash":
        tests[2]["contact"] = ["bed"]
    elif defect == "unlit":
        views["shut"]["index"] = 1
    elif defect == "gap":
        report["bed"][1] = 2.31
    elif defect == "step":
        poses[2][2] = 5.59
    elif defect == "missing":
        details.pop("entry_clear")
    elif defect == "shifted":
        views["rising"]["plate"][0] = 2.24
    elif defect == "distance":
        views["half"]["separation"] = .065
    with pytest.raises(ValueError):
        er.check_hatch_views(study, report)


@pytest.mark.parametrize("defect", [None, "spread", "overlap", "missing", "extra", "unrelated", "moved"])
def test_storage_front_triangle_matches_game_blockers(defect):
    jars = [[x, y, .169] for x in (2.529, 3.068) for y in (2.88, 3.234, 3.583, 3.932)]
    jars.extend([[2.807, .207, .215], [3.298, .187, .215], [2.814, .683, .215]])
    items = [["卧 · 陶酒坛."+str(i), *a] for i, a in enumerate(jars)]
    room = {"contacts": [[[61+i, 29+i], .11, "卧 · 红封.002"] for i in range(3)]}
    if not defect:
        assert er.check_jar_groups({"jars": items}, room) == dict(
            doorJars=3, backJars=8, westGapMm=476, southGapMm=491)
        return
    if defect == "spread":
        items[-1][2] = .86
    elif defect == "overlap":
        items[1][2] = 2.89
    elif defect == "missing":
        items.pop()
    elif defect == "extra":
        items.append(items[0])
    elif defect == "unrelated":
        room["contacts"][0][2] = "桌子"
    elif defect == "moved":
        items[-2][2] = .365
    with pytest.raises(ValueError):
        er.check_jar_groups({"jars": items}, room)


@pytest.mark.parametrize("defect", [
    None, "missing_map", "folded_camera", "underscan", "lamp_pokes_through",
    "wrong_height", "duplicate", "clip", "saved_span", "missing_landing", "adjacent_room", "floor",
])
def test_inn_light_envelope_and_saved_cuts(defect):
    study = SimpleNamespace(project="house", layout="map", instance="yuhang_after")
    frames = {}
    for key in ("hall", "loft"):
        frames[key] = dict(camera="after_"+key+"_plan", projection="ORTHO", z=6.2,
                           axis=[0,0,-1], span=er.inn_plan_frame(key)[0],
                           layoutSpan=er.inn_plan_frame(key)[0], clip=er.inn_plan_clip(key, 6.2))
    rows = [dict(name=n, dim=[3.61, 1.37], probes=321, examined=321,
                 extreme=[-.75, -3.25, 7.934], gap=2.) for n in
            ("廊外日光.001", "转角天光", "楣间返光")]
    for name, (lower, upper) in er.ROOM_LIGHT_BOUNDS.items():
        x, y, z = center = [(a + b)/2 for a, b in zip(lower, upper)]
        gap = 7.183 + 2.751*(1-abs(y+3.25)/10.16)**1.625 + ((x+14.794)/14.044-1)**20*.57*(abs(y+3.25)/10.16)**2-z
        rows.append(dict(name=name, dim=[.4, .4], probes=321, examined=321, extreme=center, gap=gap,
                         box=[[a-.2 for a in center], [a+.2 for a in center]]))
    record = dict(site=study.instance, project="house", layout="map", frames=frames,
                  tested=len(rows), lights=rows)
    if defect is None:
        assert er.check_inn_envelope(study, record) == dict(areaLights=len(rows), planCameras=2,
            roofClearanceMm=round(1000*min(r["gap"] for r in rows)))
        return
    if defect == "missing_map": record["layout"] = "previous"
    if defect == "folded_camera": frames["hall"]["axis"] = [0, .2, -.98]
    if defect == "underscan": rows[0]["probes"] = 300
    if defect == "lamp_pokes_through":
        rows[0].update(extreme=[-.75, -3.25, 10.216], gap=-.282)
    if defect == "wrong_height": rows[0]["extreme"][2] += .5
    if defect == "duplicate": rows[0]["name"] = rows[1]["name"]
    if defect == "clip": frames["hall"]["clip"] = .026
    if defect == "saved_span": frames["loft"]["layoutSpan"] -= 1
    if defect == "missing_landing": frames.pop("loft")
    if defect == "adjacent_room": rows[3]["box"][1][1] = -.63
    if defect == "floor": rows[3]["box"][0][2] = -.14
    with pytest.raises(ValueError):
        er.check_inn_envelope(study, record)


@pytest.mark.parametrize("defect", [
    None, "boot", "no_swing", "short_step", "wrong_storey", "collision", "turn",
    "teleport", "heel", "few_points", "wrong_space", "no_actor",
])
def test_clothed_rehearsal_requires_two_feet_and_complete_turns(defect):
    study = SimpleNamespace(project="house", layout="map", instance="yuhang", space="yuhang.middle")
    trace = [["门至桌边", "走位", i*.06, 0, 3.602, 0., .7] for i in range(18)]
    trace += [["门至桌边", "回身", 1.02, 0, 3.602, i*math.pi/12, 0.] for i in range(24)]
    record = dict(site="yuhang", project="house", layout="map", space=study.space, boots=[
        [12,12,.002,.002,0] for _ in trace], trace=trace, samples=len(trace)*1304,
        poses=len(trace), ground=[], intersections=[], standing=1.77, shoulder=.55)
    if defect is None:
        assert er.check_dressed_routes(study,record) == dict(poses=42, rehearsalRoutes=1, fullTurns=1)
        return
    if defect == "boot": record["boots"][0][0] = 0
    if defect == "heel": record["boots"][1][3] = .102
    if defect == "turn": trace[-1][5] = trace[-2][5]
    if defect == "few_points": record["samples"] = 24
    if defect == "wrong_space": record["space"] = "yuhang.west"
    if defect == "wrong_storey": trace[-1][4] = .002
    if defect == "no_swing":
        for t in trace: t[-1] = 0.
    if defect == "short_step":
        for t in trace: t[2] *= .1
    if defect == "teleport": trace[2][2] += .03
    if defect == "collision": record["intersections"] = [[3, "衣袖碰椅背"]]
    if defect == "no_actor": record["shoulder"] = .12
    with pytest.raises(ValueError):
        er.check_dressed_routes(study,record)


@pytest.mark.parametrize("defect", [
    None, "ground", "intersections", "stale", "missed_turn", "sideways",
    "no_reach", "missing_still", "clipped", "duplicate_point", "wrong_room",
])
def test_sickbed_requires_measured_rehearsal(defect):
    details = {name: object() for name in ("门槛等身排演", "绕椅等身排演", "床边等身排演")}
    study = SimpleNamespace(space="yuhang.sickbed", instance="yuhang", project="project",
                            layout="layout", details=details)
    room = dict(space=study.space, samples=25, neighbours=1, min_radius=.18, buffer=.025,
                min_distance=[.22], points=[[[86,10], [1.3, -1,0]], [[87,10], [1.7,-1,0]]])
    trace = [["过门",1.5,-1.8,0,0,0,0], ["过门",1.5,-.4,0,0,0,0],
             ["绕椅",2.8,1.7,0,0,0,0], ["弯身探手",4.9,4.4,0,0,1,0]]
    actions = ("门内回身", "椅后回身", "床边回身")
    trace.extend([name, 1.5, .5, 0, i*math.pi/12, 0, 0] for name in actions for i in range(24))
    record = dict(site=study.instance, space=study.space, layout=study.layout, project=study.project,
                  trace=trace, poses=len(trace), samples=30000, standing=1.77, shoulder=.55,
                  by={"过门":2, "绕椅":1, "弯身探手":1, **dict.fromkeys(actions,24)},
                  intersections=[], ground=[])
    points = {(86,10), (87,10)}
    if defect is None:
        assert er.check_blocking(study, record, room, points)["poses"] == len(trace)
        return
    if defect in ("ground", "intersections"):
        record[defect] = [0]
    elif defect == "stale":
        record["project"] = "old"
    elif defect == "missed_turn":
        trace[-1][4] = trace[-2][4]
    elif defect == "sideways":
        trace[0][1] = 4
    elif defect == "no_reach":
        trace[3][5] = 0
    elif defect == "missing_still":
        details.pop("床边等身排演")
    elif defect == "clipped":
        room["min_distance"] = [.19]
    elif defect == "duplicate_point":
        room["points"].append(room["points"][0])
    elif defect == "wrong_room":
        room["space"] = "yuhang.bed"
    with pytest.raises(ValueError):
        er.check_blocking(study, record, room, points)


class Node(BaseModel):
    parent: str | None
    origin: int = 0


class Door(BaseModel):
    start: str
    end: str
    size: int


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.fixture
def case(tmp_path):
    owner = tmp_path / "ai_videos" / "test"
    tree = SimpleNamespace(
        nodes={"hall": Node(parent="inn"), "bed": Node(parent="inn"), "inn": Node(parent=None)},
        passages=[Door(start="hall", end="bed", size=1)],
    )

    def put(name, body):
        path = owner / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = body if isinstance(body, str) else json.dumps(body)
        path.write_bytes(text.encode())
        return dict(path=path.relative_to(tmp_path).as_posix(), sha256=digest(text))

    checkpoint = put("start.rpg", "start")
    photos = {v: digest("photo " + v) for v in get_args(er.Angle)}
    pictures = {v: put(v + ".jpg", "model " + v) for v in photos}
    project, layout = digest("project"), digest("layout")
    state = SimpleNamespace(
        instance="inn", blender=SimpleNamespace(sha256=project), layout=SimpleNamespace(sha256=layout),
        views={k: SimpleNamespace(sha256=v) for k, v in photos.items()},
        inspection=SimpleNamespace(fingerprint="pinned"),
    )
    rounds = []
    for worker in ("early", "challenge", "final"):
        thread = str(uuid4())
        result = "FAIL" if worker == "early" else "PASS"
        blockers = ["position"] if worker == "early" else []
        header = dict(status="complete", role="validator", level="environment", work_unit_id="bed",
                      worker_id=worker, verdict=result, blockers=blockers)
        report = put(worker + "/independent.md", "---\n" + json.dumps(header) + "\n---\nReport")
        routes = []
        decisions = []
        for run in (1, 2):
            folder = f"{worker}/walk{run}/"
            steps = []
            for n in range(3):
                filename = f"{n:02}.png"
                saved = put(folder + filename, f"frame {run} {n}")
                steps.append(dict(frame=filename, sha256=saved["sha256"], map=1, x=n, y=run, seq=f"G{run}...."))
            routes.append(put(folder + "walk.json", steps))
            decisions.append(dict(issuedAt=str(run - 1), reviewedAt=str(run),
                                  keys=[str(run)] * 2, returned=[s["sha256"] for s in steps]))
        turns = [dict(turn=str(i), result=digest("response"+str(i)), request=digest("in"+str(i))) for i in range(5)]
        turns[4]["result"] = report["sha256"]
        shared = dict(thread=thread, game=digest("PAL"), report=report["sha256"])
        trace = put(worker + "/interaction.json", dict(**shared, independent=True, routes=decisions,
                                                       turns=turns, baseline=turns[3]["result"]))
        inputs = [*pictures.values(), *(dict(path=f"{v}.png", sha256=h) for v, h in photos.items())]
        bundle = put(worker + "/bundle.json", [[str(i), v["path"]] for i, v in enumerate(inputs)])
        facts = put(worker + "/evidence.txt", project)
        audit = put(worker + "/audit.json", dict(**shared, identity="bed", checkpoint=checkpoint["sha256"],
                    walks=[r["sha256"] for r in routes], bundle=bundle["sha256"], inputs=inputs, evidence=facts["sha256"]))
        rounds.append(dict(report=report, routes=routes, interaction=trace, audit=audit, response="findings"))
        state.inspection.reviewer = thread
    grid = dict(seen=[[0, 0], [1, 0]], blocked=[[2, 0]],
                trace=[[[0, 0], 3, [1, 0]], [[1, 0], 3, [1, 0]]])
    survey = put("grid.json", grid)
    test = put("measure.json", dict(grid=survey["sha256"], project=project, layout=layout, issues=[],
                                    site="inn", standing=2, neighbours=1, blocked=1))
    study = dict(schemaVersion=er.RULE, space="bed", instance="inn", project=project, layout=layout,
                 spatial=er.spatial_fingerprint(tree, "bed"), viewFiles=photos, comparisons=pictures,
                 observations={k: "note" for k in get_args(er.Dimension)}, limits="static", checkpoint=checkpoint,
                 rounds=rounds, measurements=dict(survey=survey, evaluation=test))

    def validate():
        evidence = er.File.model_validate(put("study.json", study))
        return er.validate(owner, state, "bed", evidence, lambda _: "pinned", tree)

    def change(ref, edit):
        path = tmp_path / ref["path"]
        content = json.loads(path.read_bytes())
        edit(content)
        ref.update(put(path.relative_to(owner), content))

    return SimpleNamespace(tree=tree, state=state, owner=owner, study=study, final=rounds[-1], put=put,
                           validate=validate, grid=grid, change=change)


def test_preserves_rejections_before_approval(case):
    result = case.validate()
    assert [r["verdict"] for r in result["rounds"]] == ["FAIL", "PASS", "PASS"]
    assert result["rounds"][0]["walks"] == []
    frame = result["rounds"][-1]["walks"][0][1]
    assert frame["path"].endswith("final/walk1/01.png") and frame["keys"] == "1"
    assert result["stats"] == dict(standing=2, blocked=1, routes=1)


def test_checks_source_video_and_alignment(case):
    sheet = case.put("still.jpg", "stills")
    index = case.put("match.json", dict(source=case.put("edit.mp4", "video"), image=sheet,
        probe=dict(r_frame_rate="24/1", nb_frames="96"), matches=[dict(tile=1, frame=48, sec=2, mae=1.5)]))
    footage = er.Footage(**sheet, title="CUT", alignment=index)
    study = er.Study.model_validate(case.study)
    assert study.space not in er.INN_INTERIORS
    assert er.check_footage(case.owner, footage, study)["start"] == 2
    (case.owner / "edit.mp4").write_bytes(b"changed")
    with pytest.raises(ValueError, match="内容已变化"):
        er.check_footage(case.owner, footage, study)
    case.put("edit.mp4", "video")
    case.change(index, lambda m: m["matches"][0].update(frame=99))
    footage = er.Footage(**sheet, title="CUT", alignment=index)
    with pytest.raises(ValueError, match="时码不符"):
        er.check_footage(case.owner, footage, study)


def test_requires_clearance_for_working_hatch(case):
    case.change(case.study["measurements"]["evaluation"], lambda s: s.update(hatch={"closed": True}))
    with pytest.raises(ValueError, match="人物和开合净空"):
        case.validate()


@pytest.mark.parametrize("where", ["parent", "other", "connection"])
def test_rejects_spatial_drift(case, where):
    if where == "connection":
        case.tree.passages[0].size += 1
    else:
        case.tree.nodes["inn" if where == "parent" else "hall"].origin += 1
    with pytest.raises(ValueError, match="空间定位"):
        case.validate()


def test_rejects_single_or_reused_review(case):
    case.study["rounds"] = [case.final]
    with pytest.raises(ValidationError):
        case.validate()
    case.study["rounds"].append(case.final)
    with pytest.raises(ValueError, match="重复会话"):
        case.validate()


def test_rejects_ignoring_final_rejection(case):
    case.study["rounds"].reverse()
    with pytest.raises(ValueError, match="仍有阻断项"):
        case.validate()


def test_requires_two_successive_reviews_of_current_material(case):
    case.study["rounds"].pop(1)
    with pytest.raises(ValueError, match="仍有阻断项"):
        case.validate()


def test_penultimate_review_must_match_the_current_project(case):
    challenge = case.study["rounds"][-2]
    changed = case.put("challenge/evidence.txt", digest("old project"))
    case.change(challenge["audit"], lambda audit: audit.update(evidence=changed["sha256"]))
    with pytest.raises(ValueError, match="未审当前工程"):
        case.validate()


def test_surveyed_doors_need_crossings_at_the_correct_elevation():
    door = dict(axis="Y", origin=[2., 0., 3.6], width=1.)
    assert er.crosses_opening([[2., 1., 3.6], [2., -1., 3.6]], door)
    assert not er.crosses_opening([[2., 1., 0.], [2., -1., 0.]], door)
    assert not er.crosses_opening([[2.4, 1., 3.6], [2.4, -1., 3.6]], door)
    assert not er.crosses_opening([[2., 1., 3.6], [2., .1, 3.6]], door)


@pytest.mark.parametrize("error", ["stale", "missing", "repeat", "step", "contacts", "ceiling", "stations"])
def test_inn_traversal_rejects_partial_or_stale_measurements(error):
    import math
    subject = SimpleNamespace(space="yuhang.hall", instance="inn", project="p", layout="l")
    doors, paths = [], {}
    for i, room in enumerate(["bed", "middle", "west", "store", "sickbed", "kitchen", "inn"]):
        z = 3.6 if i < 3 else 0.
        doors.append(dict(start=room, end="loft" if i < 3 else "hall", height=2., width=1.,
                          axis="Y", origin=[i, 0., z], over="lintel", under="floor",
                          jambs=["left", "right"], sill=.04))
        paths[room] = dict(trace=[[i, .5, z], [i, -.5, z]], stations=24, distance=1.,
                           minFree=[.28], ceiling=[2.], gaps=[], contacts=0, blocked=[], examples=[], steps=[])
    trace = [[-i*.34, -3., i*.18] for i in range(21)]
    paths["stairs"] = dict(paths["bed"], trace=trace, steps=[[p.copy(), "wood"] for p in trace],
                           stations=len(trace), distance=20*math.hypot(.34, .18))
    record = dict(site="inn", project="p", layout="l", incomplete=[], contacts=[],
                  portals=doors, measurements=paths)
    assert er.check_traversal(subject, record) == dict(doorways=7, crossings=8, checkpoints=189)
    if error == "stale":
        record["layout"] = "new"
    elif error == "missing":
        doors.pop()
    elif error == "repeat":
        paths["duplicate"] = paths["bed"]
    elif error == "step":
        paths["stairs"]["steps"][5][0][2] += .2
    elif error == "contacts":
        paths["bed"]["contacts"] = 1
    elif error == "ceiling":
        paths["west"]["ceiling"] = [1.7]
    elif error == "stations":
        paths["store"]["stations"] -= 1
    with pytest.raises(ValueError):
        er.check_traversal(subject, record)


def test_inn_distances_and_sashes_are_measured():
    study = SimpleNamespace(space="yuhang.bed", project=digest("project"))
    room = dict(min_radius=.18, min_distance=[.212, "table"], narrow=[])
    data = dict(project=study.project, long=[[1, 0], [1.4, 3]], short=[[2.4, 1], [2.8, 3]],
                bed=[[.2, 5], [2.26, 6]], window=[[2.57, 6], [4.34, 6]], footGap=.31,
                freePassage=1, table=[[4, 6]], chair=[[4, 5], [4.5, 5.55]], chairGap=.45,
                openings=[[0, [0]*4], [78, [78, -78, 78, -78]], [0, [0]*4]], intersections=[])
    assert er.check_inn_details(study, room, room, data)["deskGapMm"] == 450
    for key, value in (("chairGap", .12), ("intersections", [1]), ("short", [[2.4, 1], [2.8, 2]]),
                       ("openings", [[0, [0]*4]]), ("project", digest("old")),
                       ("footGap", .05), ("window", [[1.01, 6], [2.78, 6]])):
        with pytest.raises(ValueError):
            er.check_inn_details(study, room, room, {**data, key: value})
    room["min_distance"] = [.193, "chair"]
    with pytest.raises(ValueError, match="通行余量"):
        er.check_inn_details(study, room, room, data)


def storage_samples():
    return dict(contacts=[[[63, 22], 0., "卧 · 横编.026"], [[64, 21], .145, "卧 · 草编包角"],
                          [[64, 22], 0., "卧 · 灰褐矮方物"]],
                thresholdTrace=[[i*.014, "卧 · 门槛木" if 0 < i < 9 else "地砖", .039] for i in range(10)])


def test_storage_checks_low_prop_and_riser_clearance():
    study = SimpleNamespace(space="yuhang.store", project=digest("store"))
    room = dict(min_radius=.18, minimum=[.211, "tile"], narrow=[], lowThreshold=.016,
                **storage_samples(), steps=list(range(8)))
    details = dict(project=study.project, fabric=[[0, 1, .001], [.57, 1.61, .024]],
                   hem=4, woven=118, timber=[[[x, 5, 0], [x+.2, 6, x/5]] for x in range(1, 7)], matSpace=.36)
    assert er.check_inn_details(study, room, room, details)["fabricMm"] == 23
    for trace in ([], [[.12, "false", .10]] + room["thresholdTrace"][1:], room["thresholdTrace"][1:]):
        with pytest.raises(ValueError, match="门槛"):
            er.check_inn_details(study, room, {**room, "thresholdTrace": trace}, details)
    for changes in (dict(contacts=[]), dict(lowThreshold=.05)):
        with pytest.raises(ValueError, match="编织物"):
            er.check_inn_details(study, room, {**room, **changes}, details)
    for changes in (dict(hem=0), dict(woven=0), dict(fabric=[[0, 0, 0], [1, 1, .08]])):
        with pytest.raises(ValueError, match="编织物"):
            er.check_inn_details(study, room, room, {**details, **changes})


def test_route_chart_cannot_fold_or_skip_checks():
    study = SimpleNamespace(space="yuhang.west")
    points = {(0, 0), (1, 0), (0, -1)}
    table = [[[0, 0], [0., 0., 3.6]], [[1, 0], [.4, 0., 3.6]], [[0, -1], [0., .4, 3.6]]]
    record = dict(space=study.space, points=table, min_radius=.18, buffer=.025, min_distance=[.21], samples=17)
    assert er.check_projection(study, record, points)["routeSamples"] == 17
    for changes in (dict(points=table+table[:1]), dict(points=table[:2]), dict(samples=16),
                    dict(points=table[:2]+[[[0, -1], [0., .4, 0.]]]), dict(min_distance=[.191]),
                    dict(points=table[:2]+[[[0, -1], [0., -.4, 3.6]]]),
                    dict(points=table[:2]+[[[0, -1], [math.nan, .4, 3.6]]])):
        with pytest.raises(ValueError):
            er.check_projection(study, {**record, **changes}, points)
    folded = [table[0], [[1, 0], [.2, .4, 3.6]], [[0, -1], [.4, .2, 3.6]]]
    with pytest.raises(ValueError, match="折叠"):
        er.check_projection(study, {**record, "points": folded}, points)


@pytest.mark.parametrize("kind", ["yuhang", "yuhang_after"])
def test_cameras_stay_with_the_selected_inn_instance(kind):
    after = kind.endswith("_after")
    prefix = "after_" if after else ""
    study = SimpleNamespace(space="yuhang.hall", instance=kind, project="sha", layout="grid",
                            details={"邻间": SimpleNamespace(path=f"images/house_{kind}/loft_wide.jpg")},
                            comparisons={"俯视布局": SimpleNamespace(path=f"images/plans_{kind}/hall_plan.jpg")})
    rows = {name: dict(camera=prefix+name, blocked=0, rays=493, center=77, near=0,
                        axis=[3., "桌面"], needsReview=False, nearSubject=False)
            for name in ("hall_front", "hall_reverse", "hall_side", "hall_wide", "loft_wide")}
    record = dict(project=study.project, site=kind, layout=study.layout, frusta=rows)
    assert er.check_visibility(study, record)["sightlines"] == 493*5
    for key in ("hall_front", "loft_wide"):
        rows[key]["camera"] = ("" if after else "after_")+key
        with pytest.raises(ValueError):
            er.check_visibility(study, record)
        rows[key]["camera"] = prefix+key
    if after:
        study.comparisons["俯视布局"].path = "images/plans_yuhang/hall_plan.jpg"
        with pytest.raises(ValueError, match="混用"):
            er.check_visibility(study, record)


def test_camera_analysis_recomputes_near_obstruction_and_latch_target():
    study = SimpleNamespace(space="yuhang.bed", instance="yuhang", project="new", layout="v1",
                            details={"开口": SimpleNamespace(path="images/yuhang/hinge_open.jpg"),
                                     "柴房": SimpleNamespace(path="images/yuhang_store/dark_open.jpg")})
    rows = {name: dict(camera=name, blocked=0, rays=493, center=77, near=0, axis=[2., "木梁"],
                       needsReview=False, nearSubject=False) for name in
            ("bed_front", "bed_side", "bed_reverse", "bed_wide", "bed_hinge", "store_dark", "bed_latch")}
    rows["bed_latch"].update(nearSubject=True, axis=[.527, "卧 · 床脚内藏木舌"], blocked=50)
    record = dict(project=study.project, site=study.instance, layout=study.layout, frusta=rows)
    assert er.check_visibility(study, record)["sightlines"] == 493 * 7
    for name, changes in (("bed_reverse", dict(blocked=70)), ("bed_latch", dict(axis=[.527, "床帘"])),
                          ("bed_wide", dict(rays=125)), ("bed_side", dict(near=320)),
                          ("bed_front", dict(camera="bed_reverse")), ("store_dark", dict(axis=[math.nan, ""]))):
        with pytest.raises(ValueError):
            er.check_visibility(study, {**record, "frusta": {**rows, name: {**rows[name], **changes}}})
    del rows["store_dark"]
    with pytest.raises(ValueError, match="细节机位"):
        er.check_visibility(study, record)


@pytest.mark.parametrize("defect", [None, "other", "small", "through", "vis", "angle", "skip", "order", "short"])
def test_kitchen_carry_tracks_the_entire_route_and_the_approach(defect):
    images = {k: SimpleNamespace(path=f"images/kitchen_{k}.jpg") for k in er.KITCHEN_POSES}
    study = SimpleNamespace(space="yuhang.kitchen", instance="yuhang", project="a", layout="b",
                            measurements=SimpleNamespace(rehearsal=SimpleNamespace(sha256="id")), details=images)
    legs = [(-5.6, -8.55), (-7.46, -8.55), (-10.5, -8.55), (-10.5, -7.57), (-10.5, -3.067)]
    rehearsal = dict(trace=[["行走", "路面", *p] for p in legs for _ in range(70)], poses=350)
    record = dict(site=study.instance, space=study.space, project="a", layout="b", source="id", count=350,
                  contacts=[], tray=.448, tests=[[i, 1640, 0] for i in range(350)],
                  reach=[dict(bend=.73*i/18, point=[-10.6, -2.10, .965], under="铸铁锅", distance=.132, clashes=0)
                         for i in range(19)],
                  views={n: dict(index=70*i, targets=[dict(occluder="", frame=[.5, .5, 2.]) for _ in range(2)])
                         for i, n in enumerate(er.KITCHEN_POSES)})
    if defect is None:
        assert er.check_carrying(study, record, rehearsal) == dict(carryPoses=350, reachPoses=19,
                                                                 trayMm=448, handGapMm=132)
        return
    if defect == "other":
        record["source"] = "other"
    elif defect == "small":
        record["tray"] = .11
    elif defect == "through":
        record["reach"][7]["clashes"] = 1
    elif defect == "vis":
        record["views"]["bend"]["targets"][1]["occluder"] = "屏风"
    elif defect == "angle":
        record["reach"][4]["bend"] = .99
    elif defect == "skip":
        record["tests"].pop(201)
    elif defect == "order":
        record["views"]["sill"]["index"] = 0
    elif defect == "short":
        record["reach"][-1]["under"] = "砖地"
    with pytest.raises(ValueError):
        er.check_carrying(study, record, rehearsal)


def test_sickbed_requires_head_support_and_clear_views():
    images = {k: SimpleNamespace(path=f"images/sickbed_{k}.jpg") for k in er.BED_REST}
    study = SimpleNamespace(space="yuhang.sickbed", instance="yuhang", project="new", layout="v1", details=images)
    record = dict(space=study.space, project=study.project, layout=study.layout, site=study.instance,
                  steps=[dict(offset=i, support="长枕浅驼布套", contacts=[], compressionSamples=23, occiputGap=.002,
                            heelGap=[.007, .007], span=1.65, surface=.63, pillowTop=.84, center=.94,
                            neckSamples=103, pitch=27.6)
                         for i in (0., -.025, .025, -.047, .047)],
                  temporaryDuvetContacts=0, cameras={k: dict(hit="排演 · 卧榻", nose=[.5, .6, 1.]) for k in images})
    assert er.check_resting(study, record)["recumbentPoses"] == 5
    for changes in (dict(support="床板"), dict(compressionSamples=0), dict(contacts=["木头"]),
                    dict(neckSamples=0), dict(pitch=65.),
                    dict(occiputGap=.07), dict(heelGap=[-.001, .007]), dict(offset=.025)):
        steps = [{**record["steps"][0], **changes}, *record["steps"][1:]]
        with pytest.raises(ValueError):
            er.check_resting(study, {**record, "steps": steps})
    with pytest.raises(ValueError):
        er.check_resting(study, {**record, "temporaryDuvetContacts": 1})
    record["cameras"]["rest"]["hit"] = "帷帐"
    with pytest.raises(ValueError, match="面部"):
        er.check_resting(study, record)


def test_store_measures_continuous_treads_and_mat():
    study = SimpleNamespace(space="yuhang.store", project=digest("project"))
    room = dict(minimum=[.212, "door"], narrow=[], steps=list(range(8)),
                lowThreshold=.016, **storage_samples())
    data = dict(project=study.project, matSpace=.345, timber=[[[n, 1], [n+1, 2, n/5]] for n in range(6)],
                fabric=[[0, 0, 0], [.58, .62, .024]], woven=118, hem=4)
    assert er.check_inn_details(study, dict(min_radius=.18), room, data)["treads"] == 6
    data["timber"][1][0][1] = 1.32
    with pytest.raises(ValueError, match="前沿"):
        er.check_inn_details(study, dict(min_radius=.18), room, data)


@pytest.mark.parametrize("change", [
    lambda trace: trace["routes"][0].update(keys=["2", "2"]),
    lambda trace: trace["routes"][1].update(returned=[]),
    lambda trace: trace["routes"][1].update(reviewedAt="4"),
    lambda trace: trace.update(independent=False),
    lambda trace: trace.update(baseline=digest("changed")),
])
def test_requires_blind_play_before_work_is_shown(case, change):
    case.change(case.final["interaction"], change)
    with pytest.raises(ValueError):
        case.validate()


def test_rejects_missing_game_frame(case):
    (case.owner / "final/walk1/01.png").unlink()
    with pytest.raises(ValueError, match="复核材料缺失"):
        case.validate()


def test_requires_reviewed_images(case):
    case.change(case.final["audit"], lambda data: data["inputs"].pop())
    with pytest.raises(ValueError, match="未完整发送"):
        case.validate()


def test_new_photograph_invalidates_inspection(case):
    case.state.views["正向"].sha256 = digest("replacement")
    with pytest.raises(ValueError, match="复核版本"):
        case.validate()


def test_model_is_not_a_photograph(case):
    case.study["comparisons"]["正向"] = case.study["comparisons"]["反向"]
    with pytest.raises(ValueError, match="混用"):
        case.validate()


@pytest.mark.parametrize("change", [
    lambda grid: grid["trace"].pop(),
    lambda grid: grid["trace"][0].__setitem__(1, 0),
    lambda grid: grid["trace"][1].__setitem__(0, [0, 0]),
    lambda grid: grid["seen"].append([0, 0]),
    lambda grid: grid["blocked"].append([9, 8]),
])
def test_requires_actual_survey_coverage(case, change):
    change(case.grid)
    with pytest.raises(ValueError):
        er.check_grid(case.grid)


def test_loft_requires_both_landings_and_three_specific_rooms():
    def pt(level, u, v):
        return dict(map=level, x=16*(u-v), y=8*(u+v))
    top, bottom = pt(4, 121, 49), pt(4, 131, 52)
    routes = [[top, bottom, top]]
    routes += [[top] + [pt(2, u, v-i) for i in range(3)] for u, v in [(38, 9), (108, 30), (60, -14)]]
    er.check_gallery_visits(routes)
    for wrong in [routes[:-1], [[top, bottom]] + routes[1:], routes[:3] + [routes[1]],
                  routes[:-1] + [[top, pt(2, 60, 30), pt(2, 61, 30), pt(2, 62, 30)]]]:
        with pytest.raises(ValueError):
            er.check_gallery_visits(wrong)


def clear_pose(**kwargs):
    return dict(targets=[dict(frame=[.55, .52, 1.9], occluder="") for _ in range(2)], **kwargs)


@pytest.mark.parametrize("defect", ["", "lift", "hit", "turn", "sill", "direction", "stale", "occluded"])
def test_gallery_stairs_bind_boot_support_sills_and_camera_positions(defect):
    def ref(name):
        return SimpleNamespace(sha256=digest(name))
    adjacent = {"west": -7.59, "middle": .355, "bed": 7.75}
    fields = SimpleNamespace(rehearsal=ref("loft"), traversal=ref("through"),
                             neighbourRoutes={key: ref(key) for key in adjacent})
    study = SimpleNamespace(space="yuhang.loft", instance="yuhang", project="p", layout="l", measurements=fields,
                            details={k: SimpleNamespace(path=f"loft_block{k}.jpg") for k in er.GALLERY_POSES})
    model = dict(site="yuhang", project="p", layout="l", prototype="human")
    traces = {k: dict(**model, space="yuhang."+k, ground=[], intersections=[],
                      trace=[["跨门", "走位", x, -1.25+i/16, 3.602, math.pi/2, 0] for i in range(31)])
              for k, x in adjacent.items()}
    rehearsal = dict(prototype="human", poses=500,
                     trace=[["廊", "转角", -9.204, y] for y in (-1.237, -2.834)] + [[]]*498)
    steps = [[[-1.28-.34*j, -2.835, .18*min(20, j)], str(j)] for j in range(22)]
    traversal = {"measurements": {"上楼梯": {"steps": steps}}}
    poses = []
    for j in range(21):
        for sign in (1, -1):
            for lead in (-1, 1):
                a, b = (j, j+1) if sign == 1 else (j+1, j)
                shoes = []
                for side in [-1, 1]:
                    k = b if side == lead else a
                    (x, y, z), name = steps[k]
                    shoes.append(dict(index=k, x=x+.056*sign, y=y-.127*sign*side, count=12,
                                      names=[name], level=z+.002, range=[z, z]))
                for phase in (.36, .5, .64):
                    x = (1-phase)*steps[a][0][0] + phase*steps[b][0][0] + .056*sign
                    h = min(steps[a][0][2], steps[b][0][2])-.022
                    poses.append(dict(step=j, direction=sign, lead=lead, phase=phase, origin=[x, y, h], shoes=shoes,
                                      head=[x, y, h+1.77], clear=1.18, ceiling="梁"))
    tests = {k: [[i, 1640, 0] for i in range(n)]
             for k, n in dict(west=31, middle=31, bed=31, loft=500, stairs=252).items()}
    views = {k: clear_pose(origin=k, index=12) for k in adjacent}
    views.update({k: clear_pose(origin="loft", index=i) for i, k in enumerate(["turn", "landing"])})
    for k, i in {"lower": 0, "stair": 9*12, "upper": 19*12, "descend": 12*12+6}.items():
        views[k] = clear_pose(origin="stairs", index=i)
    src = {k: digest(k) for k in [*adjacent, "through", "loft"]}
    record = dict(**model, space=study.space, sources=src, contacts=[], tray=.448,
                  tests=tests, footfalls=poses, views=views)
    if defect == "lift":
        poses[201]["shoes"][0]["level"] += .09
    if defect == "hit":
        tests["loft"][234][2] = 1
    if defect == "turn":
        poses[35]["phase"] = .5
    if defect == "sill":
        traces["middle"]["trace"][3][3] = -.31
    if defect == "direction":
        views["descend"]["index"] -= 6
    if defect == "stale":
        src["bed"] = digest("older")
    if defect == "occluded":
        views["turn"]["targets"][1]["occluder"] = "转柱"
    if defect:
        with pytest.raises(ValueError):
            er.check_gallery(study, record, rehearsal, traversal, traces)
    else:
        assert er.check_gallery(study, record, rehearsal, traversal, traces) == {
            "galleryLoaded": 500, "gallerySills": 93, "stairPoses": 252, "crownMm": 1180}


@pytest.mark.parametrize("defect", ["", "swap", "crate", "sleeve", "camera", "no_book", "wrong_hall"])
def test_register_must_go_around_crate_and_reach_book_without_contact(defect):
    study = SimpleNamespace(instance="yuhang", space="yuhang.hall", project="p", layout="l",
                            measurements=SimpleNamespace(rehearsal=SimpleNamespace(sha256="s")),
                            details={k: SimpleNamespace(path=f"hall_register_{k}.jpg") for k in er.COUNTER_POSES})
    points = [(-4.27, -8.56), (-5.1, -9.88), (-4.54, -11.33), (-3.60, -10.66)]
    trace = [["柜面绕到柜台后", "回身" if i < 16 else "走位", *points[i//25]] for i in range(100)]
    names = ("果盘", "浅口盘", "账卷", "算盘", "柜上蓝巾", "柜角盆栽")
    things = {k: dict(middle=[-4.26+.4*i, -9.673, 1.02]) for i, k in enumerate(names)}
    things.update({"柜台": dict(low=[-4.7, -10.2], high=[-1.5, -9.4], name="柜身"),
                   "廊口方箱": dict(high=[-5.49], name="方箱")})
    probes = [dict(y=-9.30-.081*i, h=z, w=.79, faces=[[.39, "方箱"], [.4, "柜身"]])
              for i in range(13) for z in [.12, .399, .523, .737, .962, 1.013, 1.267, 1.51, 1.759]]
    views = {k: clear_pose(index=25*i if i < 4 else None, eye=[-3., -8.5 if i == 4 else -11., 1.9])
             for i, k in enumerate(er.COUNTER_POSES)}
    reach = [dict(contacts=0, lean=.68*i/23, tip=[-3.46, -9.903+.01*i, 1.128], origin=points[3],
                  gap=.185-.005*i, hit="旧册") for i in range(24)]
    record = dict(site="yuhang", space="yuhang.hall", project="p", layout="l", source="s", objects=things,
                  probes=probes, walk=list(range(100)), turns=16, reach=reach, views=views)
    if defect == "swap":
        things["果盘"], things["账卷"] = things["账卷"], things["果盘"]
    if defect == "crate":
        things["廊口方箱"]["high"][0] += .23
    if defect == "sleeve":
        reach[15]["contacts"] = 1
    if defect == "camera":
        views["reverse"]["eye"][1] = -8.5
    if defect == "no_book":
        reach[-1]["hit"] = "台沿"
    if defect == "wrong_hall":
        record["source"] = "z"
    if defect:
        with pytest.raises(ValueError):
            er.check_register(study, record, {"trace": trace})
    else:
        assert er.check_register(study, record, {"trace": trace}) == {
            "registerPoses": 100, "registerReach": 24, "registerGapMm": 790, "registerHandMm": 70}


@pytest.mark.parametrize("after", [True, False])
@pytest.mark.parametrize("defect", [None, "wrong_instance", "reuse", "move", "float", "seats", "rotation", "drop"])
def test_inn_state_tracks_the_fallen_bench_and_four_cups(after, defect):
    kind = "yuhang_after" if after else "yuhang"
    study = SimpleNamespace(instance=kind, space="yuhang.hall", project="p", layout="l")
    def prop(label, x, y, h=.811, span=.0496, contacts=28):
        return dict(name=label, at=[x, y, h], contacts=contacts, span=span,
                    minZ=.813 if label == "泼茶" else .811)
    props = [prop("中席白壶", 1.786, -6.204), prop("中席茶杯", 2.015, -6.03),
             prop("中席茶杯", 1.479, -6), prop("中席茶杯", 1.993, -6.4)]
    seats = [dict(at=[x, y, .43], normal=[0, 0, 1], lo=.3995, hi=.4605) for x, y in
             [(1.728, -5.276), (2.747, -6.204), (.709, -6.204), (1.728, -7.132)]]
    if after:
        seats[-1] = dict(at=[2.316279, -7.75307, .1425], normal=[.352274, -.935897, 0], lo=0, hi=.285)
        props.extend([prop("泼茶", 1.465, -6.454, .813), prop("翻茶杯", 1.345, -6.29, .833087, .074706, 2)])
    else:
        props.append(prop("中席茶杯", 1.511, -6.363))
    report = dict(instance=kind, project="p", layout="l", table=.811, props=props, seats=seats)
    if defect is None:
        assert er.check_inn_state(study, report) == dict(tableCups=4, cupsDown=int(after), seatsDown=int(after))
        return
    if defect == "reuse":
        report["project"] = "former"
    if defect == "wrong_instance":
        study.instance = "yuhang" if after else "yuhang_after"
        report["instance"] = study.instance
    if defect == "move":
        props[0]["at"][0] -= .03
    if defect == "float":
        props[-1]["minZ"] += .005
    if defect == "seats":
        seats[1] = seats[-1]
    if defect == "rotation":
        seats[-1]["normal"] = [1, 0, 0]
    if defect == "drop":
        props[-1]["contacts"] = 1
    with pytest.raises(ValueError):
        er.check_inn_state(study, report)


@pytest.mark.parametrize("defect", [None, "missing", "door", "tree", "wall", "well", "basin", "angle", "wrong_cut"])
def test_court_checks_both_frame_8169_and_the_return_route(defect):
    cameras = ("cut", "lane", "street", "bend")
    study = SimpleNamespace(instance="yuhang", space="yuhang.inn", project="p", layout="l",
                            footage=[SimpleNamespace(sha256="frame", alignment=SimpleNamespace(sha256="a"))],
                            details={c: SimpleNamespace(path="inn_"+c+".jpg") for c in cameras})
    anchors = {"井心": (-.72, -20.731, .205), "蓝布洗衣盆": (.715, -20.953, .344),
               "蓝灰搭布": (.781, -20.567, .436), "红晒布": (1.229, -24.953, 1.476),
               "蓝晒布": (.119, -24.954, 1.528), "对门正中": (3.458, -26.728, 1.408),
               "巷口西墙": (-4.428, -31.364, 1.268)}
    yard = {k: dict(object=k, origin=p, center=p, hi=p, lo=p) for k, p in anchors.items()}
    yard["蓝布洗衣盆"].update(lo=[.28, -21.392, 0], hi=[1.155, -20.514, .567])
    yard["蓝灰搭布"].update(lo=[.48, -20.737, .121], hi=[1.074, -20.453, .591])
    rays = {k: {n: [.5, .5, "", 0] for n in ("巷口", "巷里", "巷弯", "巷外")} for k in cameras}
    rays["cut"].update({k: [u, v, "", 0] for k,u,v in [
        ("井沿", .805, .609), ("井底", .805, .735), ("左檐", .378, .248), ("右檐", .793, .243),
        ("对面门", .555, .378), ("门下缘", .555, .55), ("晾衣", .702, .416), ("大缸", .385, .463),
        ("巷口", .84, .392), ("脊线", .596, .132)]})
    report = dict(instance="yuhang", project="p", layout="l", yard=yard, placement=rays,
                  cutSource=dict(frame=8169, sec=340.375, sheet="frame", alignment="a"))
    if defect is None:
        assert er.check_inn_state(study, report)["laneRays"] == 9
        return
    if defect == "missing":
        yard.pop("蓝布洗衣盆")
    if defect == "door":
        rays["cut"]["对面门"][0] += .09
    if defect == "tree":
        rays["cut"]["大缸"][2] = "树"
    if defect == "wall":
        rays["street"]["巷口"][2] = "墙"
    if defect == "well":
        yard["井心"]["center"] = (.72, -20.731, .205)
    if defect == "basin":
        yard["蓝灰搭布"]["hi"][1] = -20.534
    if defect == "angle":
        study.details.pop("bend")
    if defect == "wrong_cut":
        report["cutSource"]["frame"] = 8000
    with pytest.raises(ValueError):
        er.check_inn_state(study, report)


@pytest.mark.parametrize("defect", [None, "stem", "tip", "coarse", "skip", "one_way", "clash", "ray"])
def test_hatch_rejects_pole_contact_in_both_directions(defect):
    stem = [2.338, 2.452]
    tests = []
    for i in range(89):
        gap = .031+(.11843-.031)*i/44 if i < 44 else .11843+(.167877-.11843)*(i-44)/44
        tests.append([i, gap, .077+i/100 if i <= 78 else None])
    tests.extend([list(t) for t in tests[87::-1]])
    cap = dict(points=325, rim=36, center=[2.395, 5.987, -.125], checks=tests)
    if defect is None:
        assert er.check_cap(stem, cap) == dict(poleGapMm=31, poleSweep=177, poleSamples=57525)
        return
    if defect == "stem":
        stem[1] += .02
    if defect == "tip":
        cap["center"][2] = -.05
    if defect == "coarse":
        cap["points"] = 36
    if defect == "skip":
        tests.pop(42)
    if defect == "one_way":
        tests[-3][1] += .005
    if defect == "clash":
        tests[21][1] = tests[-22][1] = 0
    if defect == "ray":
        tests[0][2] = tests[-1][2] = None
    with pytest.raises(ValueError):
        er.check_cap(stem, cap)


@pytest.mark.parametrize("defect", [None, "picture", "angle", "lens", "axis", "pose", "displaced",
                                    "missing_pole", "obstruction", "crop", "wrong_rig"])
def test_hatch_insert_checks_camera_crop_and_visible_pole_in_the_same_place(defect):
    from pathlib import Path
    from tools import inn_hatch as rig
    files = {q: SimpleNamespace(sha256=v) for q, v in er.INSERT_VIEWS.items()}
    study = SimpleNamespace(details=files, project="p", layout="layout")
    lid = "暗板 · 提起（X 轴 −88°）"
    framing = {}
    for key, (eye, target, lens) in rig.CAMERAS.items():
        axis = [(t-e)/math.dist(target, eye) for t, e in zip(target, eye)]
        corners = [[.17, .31, "地板", .005], [.5, .61, "", 0], [.81, .28, "", 0], [.53, .056, "", 0]]
        closed = [[.49, .21, lid, .24], [.51, .3, lid, 0], *corners]
        opened = [[.49, .21, "卧 · 独杆", 0], [.51, .3, "", 0], *corners]
        framing[key] = dict(eye=[x+y for x,y in zip(rig.ORIGIN, eye)], lens=lens, axis=axis,
                            frames=[dict(angle=0, points=closed), dict(angle=88, points=opened)])
    data = dict(rig=hashlib.sha256(Path(rig.__file__).read_bytes()).hexdigest(), project="p",
                layout="layout", images={v:v for v in er.INSERT_VIEWS.values()}, framing=framing)
    if not defect:
        er.check_hatch_framing(study, data)
        return
    cut = framing["cut"]
    if defect == "picture":
        data["images"]["story_open"] = "cut"
    if defect == "angle":
        framing.pop("story")
    if defect == "lens":
        cut["lens"] *= 1.02
    if defect == "axis":
        cut["axis"][1] *= -1
    if defect == "pose":
        cut["frames"][1]["angle"] = 44
    if defect == "displaced":
        cut["frames"][0]["points"][1][1] += .02
    if defect == "missing_pole":
        cut["frames"][1]["points"][0][2] = ""
    if defect == "obstruction":
        cut["frames"][1]["points"][1][2] = "收光"
    if defect == "crop":
        cut["frames"][1]["points"][5][1] = .54
    if defect == "wrong_rig":
        data["rig"] = "stale"
    with pytest.raises(ValueError):
        er.check_hatch_framing(study, data)


@pytest.mark.parametrize("bad", [None, "axis", "contact", "miss", "frame", "angle", "clearance", "repeat", "width"])
def test_bedroom_swept_opening_not_just_endpoints(bad):
    study = SimpleNamespace(instance="yuhang", project="m", layout="l")
    def widths(north):
        return [[6.27 + i*.01, -1.807, north, north+1.807, "栏杆", "门扇"] for i in range(297)]
    record = dict(instance="yuhang", project="m", layout="l", groups=[466, 70, 70],
                  angles=[-172, 172], axes=[[7.099, -.624, 3.653], [8.401, -.624, 3.653]],
                  contacts=[], sweep=[[i, 0, 0, 0] for i in range(173)],
                  aisle=widths(-.798), swing=widths(-1.27))
    if bad == "axis":
        record["axes"][1][1] += .08
    if bad == "contact":
        record["contacts"] = ["门框"]
    if bad == "miss":
        record["sweep"].pop(42)
    if bad == "frame":
        record["sweep"][7][1] = 2
    if bad == "angle":
        record["angles"] = [-90, 90]
    if bad == "clearance":
        record["aisle"][32] = widths(-1.12)[32]
    if bad == "repeat":
        record["swing"][210] = record["swing"][209]
    if bad == "width":
        record["aisle"][31][3] += .03
    if bad:
        with pytest.raises(ValueError):
            er.check_door_opening(study, record)
    else:
        assert er.check_door_opening(study, record) == dict(doorAngles=173, doorSections=297,
                                                            openAisleMm=1009, quarterAisleMm=537)


@pytest.mark.parametrize("bad", [None, "rewind", "cut", "clash", "stale", "yaw", "misstep", "home"])
def test_west_tray_passes_the_sill_both_ways(bad):
    study = SimpleNamespace(instance="yuhang", project="a", layout="b", space="yuhang.west")
    trace = []
    way = [(-8.454, -2.835), (-9.204, -2.835), (-9.204, -1.333),
           (-7.59, -1.071), (-7.59, -.5), (-7.59, .626), (-8.444, .626), (-8.444, 1.968)]
    for path in ("梯头经北廊入西间", "西间端盘回梯头"):
        for (x,y),(x1,y1) in zip(way, way[1:]):
            for i in range(26):
                trace.append([path, i, x+(x1-x)*i/25, y+(y1-y)*i/25, 3.6, 0])
        way.reverse()
    common = dict(site="yuhang", space="yuhang.loft", project="a", layout="b", prototype="same")
    refs = {k: SimpleNamespace(sha256=k) for k in ["west", "middle", "bed", "loft", "through"]}
    record = dict(**common, contacts=[], tray=.448, sources={k:k for k in refs},
                  tests=dict(loft=[[i, 1855, 0] for i in range(len(trace))]))
    rehearsal = dict(**common, ground=[], intersections=[], trace=trace, poses=len(trace))
    if bad == "rewind":
        trace[196][0] = "暂停"
    if bad == "cut":
        trace[210][2] += .16
    if bad == "clash":
        record["tests"]["loft"][102][2] = 1
    if bad == "stale":
        refs["through"].sha256 = "old"
    if bad == "yaw":
        trace[29][5] = math.pi
    if bad == "misstep":
        trace[235][4] -= .11
    if bad == "home":
        record["space"] = "yuhang.hall"
    if bad:
        with pytest.raises(ValueError):
            er.check_west_route(study, record, rehearsal, refs)
    else:
        assert er.check_west_route(study, record, rehearsal, refs)["westServicePoses"] == 364


@pytest.mark.parametrize("bad", [None, "hall", "old", "frame", "duplicate", "fuzzy", "endpoint", "part", "sheet", "variant"])
def test_room_by_original_frame_and_in_shot_switch(tmp_path, monkeypatch, bad):
    from tools.scene_assets import FILE
    owner = tmp_path / "dramas/pal"
    ep = owner / "episodes/ep01"
    folder = ep / "_internal/scene_shots"
    folder.mkdir(parents=True)
    (ep / FILE).write_bytes(b"book")
    preview = ep / "previews/ep01_cut"
    preview.mkdir(parents=True)
    ns = SimpleNamespace
    clip = ns(path="dramas/pal/episodes/ep01/previews/ep01_cut/video.mp4", sha256="f"*64)
    (preview / "preview.json").write_text(json.dumps(dict(video=clip.path, sha256="changed" if bad=="old" else clip.sha256)))
    route = ns(sourceSha256=clip.sha256, cues=[ns(home="kitchen", frame=9)])
    shot = ns(id="st5", productionKey="ep01_s4_st5", environment=ns(home="hall", recordedRoute=route))
    page = dict(sha=clip.sha256, shots=[dict(id="st5", start=2, end=25)])
    if bad == "variant":
        page.update(media={"c":dict(sha=clip.sha256)}, variants=[dict(shots=[dict(id="st5", clips=[
            dict(start=4, end=12, media="c")])])])
    buf = json.dumps(page).encode()
    (folder / "s4.json").write_bytes(buf)
    scene = ns(part="ep02" if bad=="part" else "ep01", shots=[shot], sheet="s4.json",
               sha256="stale" if bad=="sheet" else hashlib.sha256(buf).hexdigest())
    monkeypatch.setattr(er, "read_scene_asset_book", lambda *args: ns(scenes={"s4":scene}))
    matches = [dict(frame=f, mae=1) for f in range(9,25)]
    if bad == "frame":
        matches[0]["frame"] = 8
    if bad == "duplicate":
        matches[7]["frame"] = matches[6]["frame"]
    if bad == "fuzzy":
        matches[3]["mae"] = 8
    if bad == "endpoint":
        matches[-1]["frame"] = 25
    study = ns(space="yuhang.hall" if bad=="hall" else "yuhang.kitchen")
    if bad:
        with pytest.raises(ValueError):
            er.check_room_frames(owner, clip, study, matches)
    else:
        assert er.check_room_frames(owner, clip, study, matches) == ["ep01_s4_st5"]

@pytest.mark.parametrize("defect", [None, "missing", "displaced", "mislabel", "source", "unneeded", "stale"])
def test_inn_marker_positions_require_actual_object_bounds(monkeypatch, defect):
    layout = {"lower": {"anchors": {f"chair{i}": [f"Chair.{i}", -10., 2., 1.] for i in range(6)}}}
    layout["lower"]["anchors"]["hat"] = ["Reed", 0., 0., 0.]
    records = {label: {"name": name, "origin": xyz, "n": 24,
                       "lo": [-10., 1.6, .6], "hi": [-10., 2.4, 1.4], "centre": [-10., 2., 1.],
                       "error": math.hypot(10., 1.6, .6) if label == "hat" else 0.}
               for label, (name, *xyz) in layout["lower"]["anchors"].items()}
    correction = {"lower": {"hat": ["Reed", -10., 2., 1.]}}
    report = dict(project="a"*64, layout="b"*64, anchors={"lower": records}, overrides=correction)
    proof = er.File(path="checked/yuhang_anchors.json", sha256="c"*64)
    study = SimpleNamespace(project="a"*64, layout="b"*64, instance="yuhang", space="yuhang.lower",
                            measurements=SimpleNamespace(anchorGeometry=proof, evaluation=proof))
    if defect == "missing":
        del records["chair0"]
    if defect == "displaced":
        correction["lower"]["hat"][1] = 0.
    if defect == "mislabel":
        records["hat"]["name"] = "Chair.4"
    if defect == "source":
        records["hat"]["origin"] = [-10., 2., 1.]
    if defect == "unneeded":
        correction["lower"]["chair1"] = ["Chair.1", -10., 2., 1.]
    if defect == "stale":
        report["layout"] = "d"*64
    monkeypatch.setattr(er, "data", lambda owner, f: report if f == proof else layout)
    if defect:
        with pytest.raises(ValueError):
            er.check_anchor_geometry(None, study)
    else:
        assert er.check_anchor_geometry(None, study) == dict(anchorCount=7, correctedCount=1)


def test_yuhang_extra_rooms_are_bound_to_the_neighbor_not_a_game_room():
    assert er.INN_EXTENSION == {"yuhang.annex": "yuhang.hall", "yuhang.lower": "yuhang.kitchen"}
    for room, neighbor in er.INN_EXTENSION.items():
        assert er.INN_MAPS[room] == er.INN_MAPS[neighbor]
        assert er.INN_DESTINATIONS[room] == er.INN_DESTINATIONS[neighbor]
        study = SimpleNamespace(space=room)
        points = {(0, 0), (1, 0), (0, 1), (1, 1)}
        wrong = {"space": room, "points": [(p, [p[0]*.5, p[1]*.5, 0.]) for p in points]}
        with pytest.raises(ValueError, match="实机映射"):
            er.check_projection(study, wrong, points)


def test_inn_level_map_projects_true_door_offsets_and_rejects_unverified_portals():
    file = er.File(path="house_yuhang/loft_floor.jpg", sha256="a"*64)
    study = SimpleNamespace(space="yuhang.loft", project="b"*64, details={"楼层": file})
    points = {key: [x, .3, 8.] for key,x in [("west",.3),("middle",.51),("bed",.7),("landing",.19)]}
    record = {"views": {"loft_floor": {"span": 32, "image": file.sha256, "positions": points}},
              "project": study.project}
    tree = SimpleNamespace(passages=[SimpleNamespace(start="yuhang."+key,end="yuhang.loft",
                           kind="门",evidence=True,startPoint=(1.6,-3.6,0.)) for key in ("west","middle","bed")])
    page=er.inn_floor_map(study,record,tree)
    assert page["level"]==2 and page["camera"]=="loft"
    assert page["pins"][0] == dict(card="west", x=.25, y=.5, extension=False)
    assert page["pins"][-1]["card"]=="loft" and page["pins"][-1]["y"]==.7
    tree.passages[0].evidence=None
    with pytest.raises(ValueError,match="门洞"):
        er.inn_floor_map(study,record,tree)


def test_inn_camera_choices_use_actual_verified_images_only():
    from tools.open_environment import inn_review_angles
    items={"北廊三间房的门序":{"path":"house_yuhang/loft_three.jpg"},
           "整层剖面":{"path":"house_yuhang/loft_floor.jpg"},
           "梯下":{"path":"house_yuhang/hall_under.jpg"},
           "拿托盘":{"path":"house_yuhang/loft_blockbed.jpg"}}
    assert list(inn_review_angles("loft", items)) == [("floor","整层剖面"),("three","北廊三间房的门序")]
    assert list(inn_review_angles("hall",items))==[("under","梯下")]
