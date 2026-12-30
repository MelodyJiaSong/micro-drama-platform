"""Validate the opted-in PAL98 environment review against the selected instance.

This is an evidence check. Only the reviewer decides visual equivalence. Publishing
a new plan, mesh, master or view invalidates the previous decision.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from functools import lru_cache
from pathlib import Path
from fractions import Fraction
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
import yaml

if __package__:
    from .open_environment import inn_plan_clip, inn_plan_frame
else:
    from open_environment import inn_plan_clip, inn_plan_frame


RULE = "pal98-independent/v1"
LABEL = "实机复走与独立复核"
SHAFT_ROOMS = {"yuhang.bed", "yuhang.store"}
HATCH_STATES = ("shut", "half", "raised", "rising", "turn", "clear")
HATCH_VIEWS = {"slot_" + label for label in HATCH_STATES} | {"entry_rising", "entry_clear"}
GALLERY_POSES = ("west", "middle", "bed", "turn", "landing", "lower", "stair", "descend", "upper")
COUNTER_POSES = ("approach", "gap", "behind", "pivot", "ledger", "reverse")
KITCHEN_POSES = ("corridor", "return", "bend", "sill", "turn", "reach")
BED_REST = {"rest", "couch", "profile", "uncover"}
# The hallway and landing share map 4, but lead to different playable rooms.
INN_MAPS = {"yuhang.bed": 2, "yuhang.store": 2, "yuhang.sickbed": 3,
            "yuhang.middle": 2, "yuhang.west": 2, "yuhang.kitchen": 2,
            "yuhang.loft": 4, "yuhang.hall": 4, "yuhang.inn": 5}
# Supplemental set rooms are visible on the building plan. Only the adjoining
# areas have playable survey points. Never attribute these to a game interior.
INN_EXTENSION = {"yuhang.lower": "yuhang.kitchen", "yuhang.annex": "yuhang.hall"}
INN_MAPS.update({room: INN_MAPS[adjoining] for room, adjoining in INN_EXTENSION.items()})
INN_INTERIORS = set(INN_MAPS)
INN_DESTINATIONS = {key: ({2, 3, 5} if INN_EXTENSION.get(key, key).endswith(".hall") else {2} if key.endswith(".loft") else {4})
                    for key in INN_INTERIORS}
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Angle = Literal["正向", "反向", "侧向", "广角空间总览", "俯视布局"]
Dimension = Literal["比例与方位", "陈设与用途", "相邻空间", "动作与机位", "材质与光色", "画面连续性"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class File(Strict):
    path: Text
    sha256: Digest


class Footage(File):
    title: Text
    # The stills are the exact reviewed material. The alignment receipt binds
    # each tile back to the source cut and records its time and visual error.
    alignment: File
    palette: File | None = None


class Round(Strict):
    audit: File
    report: File
    interaction: File
    # Consecutive snapshots of the reviewer's commands and returned game frames.
    routes: list[File] = Field(min_length=2)
    response: Text


class Measurement(Strict):
    survey: File
    # A single test run can measure several rooms sharing a building.
    section: Text | None = None
    evaluation: File
    clearance: File | None = None
    # Probe local details in a room with moving casements or stepped fuel piles.
    fixtures: File | None = None
    traversal: File | None = None
    blocking: File | None = None
    resting: File | None = None
    visibility: File | None = None
    envelope: File | None = None
    rehearsal: File | None = None
    slot: File | None = None
    insert: File | None = None
    carrying: File | None = None
    counter: File | None = None
    dressing: File | None = None
    gallery: File | None = None
    leaves: File | None = None
    middlePass: File | None = None
    northWall: File | None = None
    sections: File | None = None
    anchorGeometry: File | None = None
    middleEdge: File | None = None
    kitchenDetail: File | None = None
    exteriorWalk: File | None = None
    neighbourRoutes: dict[str, File] = Field(default_factory=dict)


class Study(Strict):
    schemaVersion: Literal["pal98-independent/v1"]
    space: Text
    instance: Text
    project: Digest
    layout: Digest
    spatial: Digest
    viewFiles: dict[Angle, Digest] = Field(min_length=5, max_length=5)
    comparisons: dict[Angle, File] = Field(min_length=5, max_length=5)
    details: dict[Text, File] = Field(default_factory=dict)
    footage: list[Footage] = Field(default_factory=list)
    observations: dict[Dimension, Text] = Field(min_length=6, max_length=6)
    limits: Text
    checkpoint: File
    measurements: Measurement
    rounds: list[Round] = Field(min_length=2)


def require(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(maxsize=2048)
def file_digest(path, size, modified, changed, inode):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_at(owner, ref, extensions):
    target = owner.parent.parent / ref.path.replace("\\", "/")
    path = target.resolve()
    require(path.is_relative_to(owner.resolve()) and path.suffix.lower() in extensions and path.is_file(),
            "复核材料缺失或越界")
    stat = path.stat()
    require(file_digest(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino) == ref.sha256,
            "复核材料内容已变化")
    return path


def data(owner, ref):
    return json.loads(file_at(owner, ref, {".json"}).read_bytes())


def check_door_opening(study, record):
    """Use a swept pair and head-on cross sections, not the unobstructed endpoints alone."""
    require((record["instance"], record["project"], record["layout"]) ==
            (study.instance, study.project, study.layout)
            and record["angles"] == [-172, 172] and not record["contacts"]
            and len(record["groups"]) == 3 and min(record["groups"]) >= 60
            and len(record["axes"]) == 2
            and all(math.dist(pivot, (x, -.624, 3.653)) < .001
                    for pivot, x in zip(record["axes"], (7.099, 8.401))),
            "卧房门轴、门扇或工程版本不符")
    require(record["sweep"] == [[degree, 0, 0, 0] for degree in range(173)],
            "双门扫掠中途相碰或缺少角度")
    widths = {}
    for key in ("aisle", "swing"):
        strips = record[key]
        require(len(strips) == 297 and all(abs(x-(6.27+i*.01)) < .00001
                and -1.95 < south < -1.5 and -1.33 < north <= -.085
                and .45 < width <= 2.3 and abs(north-south-width) < .00002 and rail
                for i,(x,south,north,width,rail,fixture) in enumerate(strips)),
                "缺少门前净宽截面，或测点不在北廊")
        minimum = min(strips, key=lambda row: row[3])
        require(minimum[-1] and minimum[2] < -.62, "须测得门扇或拉手的最小净距")
        widths[key] = round(minimum[3]*1000)
    require(widths["aisle"] >= 940 and widths["swing"] <= 650, "门未贴墙全开或通行净宽不足")
    return dict(doorAngles=len(record["sweep"]), doorSections=len(record["aisle"]),
                openAisleMm=widths["aisle"], quarterAisleMm=widths["swing"])


def check_west_route(study, record, rehearsal, neighbours):
    """The doorway and landing must belong to one sampled carry, in both directions."""
    paths = {"梯头经北廊入西间": False, "西间端盘回梯头": True}
    require((record["site"], record["space"], record["project"], record["layout"]) ==
            (study.instance, "yuhang.loft", study.project, study.layout)
            and record["tray"] == .448 and not record["contacts"], "托盘过门复测版本或接触检查不符")
    for label, pointer in neighbours.items():
        require(record["sources"][label] == pointer.sha256, "梯头与西间排演须用同一版路线")
    require((rehearsal["site"], rehearsal["space"], rehearsal["project"], rehearsal["layout"]) ==
            (study.instance, "yuhang.loft", study.project, study.layout)
            and record["prototype"] == rehearsal["prototype"] and not rehearsal["ground"]
            and not rehearsal["intersections"], "西间门外排演与本版工程不符")
    trace, checks = rehearsal["trace"], record["tests"]["loft"]
    require(len(trace) == len(checks) == rehearsal["poses"], "端盘路线采样长度不符")
    waypoints = [(-8.454, -2.835), (-9.204, -2.835), (-9.204, -1.333),
                 (-7.59, -1.071), (-7.59, -.5), (-7.59, .626), (-8.444, .626), (-8.444, 1.968)]
    count = 0
    for name, reverse in paths.items():
        ids = [i for i,row in enumerate(trace) if row[0] == name]
        require(len(ids) >= 140 and ids[-1]-ids[0]+1 == len(ids), "端盘出入西客房中断")
        segment = [trace[i] for i in ids]
        seq = waypoints[::-1] if reverse else waypoints
        found = [min(range(len(segment)), key=lambda i: math.dist(segment[i][2:4], q)) for q in seq]
        require(found == sorted(set(found)) and all(math.dist(segment[i][2:4], q) < .04
                for i,q in zip(found, seq))
                and all(checks[i][0] == i and checks[i][1] >= 1600 and checks[i][2] == 0
                        and abs(trace[i][4]-3.6) < .08 for i in ids)
                and all(math.dist(a[2:4], b[2:4]) <= .07201 and
                        abs(math.remainder(b[5]-a[5], math.tau)) <= math.pi/12+.00001
                        for a,b in zip(segment,segment[1:])), "端盘转角、门槛、楼梯或朝向采样有误")
        count += len(ids)
    return dict(westServicePoses=count)


@lru_cache(maxsize=48)
def read_scene_asset_book(episode, digest):
    from tools.scene_assets import load
    return load(episode)


def check_room_frames(owner, clip, study, matches):
    """Join each still to the same cut, local shot, selected primary room and within-shot cues."""
    from tools.scene_assets import FILE, recorded_cues
    video = (owner.parent.parent / clip.path).resolve()
    keys = video.relative_to(owner.resolve()).parts
    require(len(keys) >= 5 and keys[0] == "episodes" and keys[2] == "previews",
            "接戏视频必须来自本剧预览剪辑")
    episode = owner / "episodes" / keys[1]
    preview = episode / "previews" / keys[3]
    policy = json.loads((preview / "preview.json").read_bytes())
    require(policy["sha256"] == clip.sha256 and
            (owner.parent.parent / policy["video"]).resolve() == video, "原片已更换，须重做接戏抽帧")
    sel = episode / FILE
    stat = sel.stat()
    selected = read_scene_asset_book(episode, file_digest(sel, stat.st_size, stat.st_mtime_ns,
                                                         stat.st_ctime_ns, stat.st_ino))
    source = Path(keys[3]).name
    part = policy.get("part") or source.split("_", 1)[0]
    spans = []
    for key, scene in selected.scenes.items():
        if scene.part != part:
            continue
        links = {s.id: s for s in scene.shots}
        folder = episode / "_internal/scene_shots"
        path = (folder / scene.sheet).resolve()
        require(path.is_relative_to(folder.resolve()), "接戏分镜路径越界")
        stat = path.stat()
        require(file_digest(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino)
                == scene.sha256, "原片所在分镜版本已变更")
        page = json.loads(path.read_bytes())
        for shot in page.get("shots", []):
            if page.get("sha") != clip.sha256:
                continue
            choice = links[shot["id"]]
            first, stop = shot["start"], shot["end"]
            active = choice.environment.home
            for cue in recorded_cues(choice, page):
                spans.append((first, cue.frame, choice.productionKey, active))
                first, active = cue.frame, cue.home
            spans.append((first, stop, choice.productionKey, active))
        for variant in page.get("variants", []):
            for shot in variant["shots"]:
                for cut in shot.get("clips", []):
                    if page["media"][cut["media"]]["sha"] != clip.sha256:
                        continue
                    choice = links[shot["id"]]
                    spans.append((cut["start"], cut["end"], choice.productionKey, choice.environment.home))
    observed = []
    ref = study.space.rsplit(".", 1)[-1]
    require(len(matches) == 16 and [i["frame"] for i in matches] ==
            sorted(set(i["frame"] for i in matches)), "客栈接戏须保留 16 格不同的原片帧")
    for match in matches:
        f = match["frame"]
        found = {(shot, name) for lo,hi,shot,name in spans if lo <= f < hi}
        require(len(found) == 1 and next(iter(found))[1] == ref and match["mae"] < 8,
                f"第 {f} 帧与原片镜头、实景空间或画面采样不符")
        observed.append(next(iter(found))[0])
    return list(dict.fromkeys(observed))


def check_footage(owner, item, study):
    file_at(owner, item, {".jpg", ".png", ".webp"})
    aligned = data(owner, item.alignment)
    require(aligned["image"] == dict(path=item.path, sha256=item.sha256), "抽帧图版本不一致")
    clip = File.model_validate(aligned["source"])
    file_at(owner, clip, {".mp4", ".mov", ".mkv"})
    probe = aligned["probe"]
    try:
        rate = float(Fraction(probe["r_frame_rate"]))
        count = int(probe["nb_frames"])
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError("影片帧率或长度无效") from exc
    matches = aligned["matches"]
    require(rate > 0 and matches, "抽帧记录不完整")
    for index, match in enumerate(matches, 1):
        require(match["tile"] == index and type(match["frame"]) is int and 0 <= match["frame"] < count
                and abs(match["sec"]*rate-match["frame"]) < .5 and 0 <= match["mae"] <= 255,
                "影片帧号或时码不符")
    if item.palette:
        palette = data(owner, item.palette)
        observed = {row["sha256"] for row in palette["samples"].values()}
        require(item.sha256 in observed and study.viewFiles["正向"] in observed, "光色取样未覆盖试剪或本版正向图")
    rooms = check_room_frames(owner, clip, study, matches) if study.space in INN_INTERIORS else []
    return dict(path=item.path, sha256=item.sha256, fileState="ready", productionKeys=rooms,
                count=len(matches), start=min(q["sec"] for q in matches), end=max(q["sec"] for q in matches))


def check_walk(owner, ref):
    path = file_at(owner, ref, {".json"})
    steps = json.loads(path.read_bytes())
    require(isinstance(steps, list) and len(steps) >= 3, "实机路线为空或过短")
    visited, frames, keys = set(), set(), []
    for i, step in enumerate(steps):
        name = step["frame"]
        require(re.fullmatch(r"\d+\.png", name) and int(name[:-4]) == i, "实机帧名或次序错误")
        frame = File(path=(Path(ref.path).parent / name).as_posix(), sha256=step["sha256"])
        file_at(owner, frame, {".png"})
        frames.add(frame.sha256)
        visited.add((step["map"], step["x"], step["y"]))
        if i:
            hit = re.fullmatch(r"G([0123x]+)\.{4}", step["seq"])
            require(hit, "实机按键记录异常")
            keys.append(hit[1])
    require(len(visited) >= 3 and len(frames) >= 3, "复走未覆盖不同落点")
    return tuple(keys)


def check_interaction(trace, item):
    """Verify that routes were chosen and received before the blind notes were locked."""
    turns = trace["turns"]
    order = {turn["turn"]: i for i, turn in enumerate(turns)}
    require(len(order) == len(turns) and order.get("0") == 0
            and 0 < order.get("3", -1) < len(turns) - 1
            and turns[order["3"]]["result"] == trace["baseline"]
            and turns[-1]["result"] == item.report.sha256,
            "实机观察须先于对照图审阅并保留末轮结论")
    for turn in turns:
        require(all(re.fullmatch(r"[a-f0-9]{64}", turn[k]) for k in ("request", "result")),
                "独立会话记录摘要无效")
    previous = 0
    for route in trace["routes"]:
        issued, returned = order[route["issuedAt"]], order[route["reviewedAt"]]
        require(previous <= issued < returned <= order["3"], "实机操作和回传帧顺序不符")
        previous = returned


def check_gallery_visits(walks):
    """Map 4 covers both levels. Distinguish room transitions by the recorded endpoints."""
    stair = ((4, 121, 49), (4, 131, 52))
    edges, rooms = set(), set()
    for path in walks:
        seq = [(q["map"], (q["x"]+2*q["y"])/32, (2*q["y"]-q["x"])/32) for q in path]
        require(seq[0] == stair[0], "回廊复走未从同一存档梯顶开始")
        edges.update(zip(seq, seq[1:]))
        for label, u0, v0 in (("西", 38, 9), ("中", 108, 30), ("东", 60, -14)):
            room = {(u, v) for scene, u, v in seq if scene == 2 and abs(u-u0) <= 8 and -19 <= v-v0 <= 1}
            if len(room) >= 3:
                rooms.add(label)
    require(stair in edges and stair[::-1] in edges and len(rooms) == 3,
            "缺回廊楼梯双向过渡或西、中、东三门入室的实机走查")


def check_retest(owner, study, base, trace, audit):
    """Only a fresh, reviewer-chosen probe of the current inn can close an inspection."""
    def record(n, digest):
        return data(owner, File(path=(base / n).as_posix(), sha256=digest))
    proof = record("blender.json", audit.get("retest", ""))
    req = record("check_request.json", proof["request"])
    room = study.space.split(".")[-1]
    turns = trace["turns"]
    require(proof["schemaVersion"] == "inn-live-inspection/v1"
            and proof["site"] == req["instance"] == study.instance
            and proof["room"] == req["room"] == room
            and proof["project"] == req["project"] == study.project and proof["layout"] == study.layout
            and proof["session"] == req["session"] == trace["thread"] == audit["thread"]
            and proof["triangles"] > 100 and proof["execution"] and len(turns) >= 6
            and req["issuedAt"] == turns[-2]["turn"] and req["response"] == turns[-2]["result"]
            and trace["retest"] == audit["retest"] and trace["reviewedAt"] == turns[-1]["turn"],
            "复核者自选的整楼实测与工程、指令或会话不符")
    choices = req["queries"]
    require(2 <= len(choices) <= 10 and len(set(map(tuple, choices))) == len(choices)
            and room in {c[0] for c in choices}
            and choices == [[v["route"], v["start"], v["end"]] for v in proof["results"]],
            "复核者没有自行选择本区域和另一段可复验路线")
    parent = Path(study.measurements.evaluation.path).parent
    require(parent.parent == base.parent, "实测结果与验收区域不在同一工程下")
    src = proof["source"]
    require(set(src) == {c[0] for c in choices}, "实测路线来源不全")
    sources = {}
    for tag, digest in src.items():
        require(tag in {"bed", "store", "sickbed", "loft", "west", "middle", "inn", "kitchen",
                        "hall", "lower", "annex", "loop", "pan", "load", "stairs", "branch"}, "未知实测路线")
        label = {"pan": "kitchen", "load": "loft"}.get(tag, tag)
        name = {"loop": "middleedge", "stairs": "gallery", "sickbed": "blocking_sickbed"}.get(tag, "actor_" + label)
        path = parent / f"{study.instance}_{name}.json"
        source = data(owner, File(path=path.as_posix(), sha256=digest))
        require((source["project"], source["layout"]) == (study.project, study.layout),
                "实测使用了过期排演轨迹")
        sources[tag] = source[{"stairs": "footfalls", "loop": "tests"}.get(tag, "trace")]
    count = 0
    nearest = []
    for r in proof["results"]:
        tag, a, b = r["route"], r["start"], r["end"]
        poses = r["checks"]
        require(0 <= a < b < len(sources[tag]) and len(poses) == r["count"] == b-a+1
                and not r["unsupported"] and not r["intersections"]
                and all(idx == i and n >= (1600 if tag in {"load", "stairs", "pan"} else 1300)
                        and hit == 0 and shoes == 2 for i, (idx,n,hit,shoes) in enumerate(poses, a))
                and r["standing"] >= len(poses)*20 and -.001 <= r["sole"][0] <= r["sole"][1] <= .085,
                "自选复测中有插入、失去支撑、跳姿或鞋底高度异常")
        samples = r["firstMiddleLast"]
        require([q[0] for q in samples] == sorted({a, (a+b)//2, b}), "实测回传缺开始、中间或结束位置")
        for idx, origin, shoes in samples:
            row = sources[tag][idx]
            xyz = row["origin"] if tag == "stairs" else row[4:7] if tag == "loop" else (
                row[1:4] if tag == "sickbed" else row[2:5])
            require(len(shoes) == 2 and math.dist(xyz, origin) < .001 and
                    all(o and -.001 <= d <= .085 for o,d in shoes), "实测地点或鞋底支撑与原始轨迹不符")
        if r["nearest"]:
            delta, idx, part, other, pt, on = r["nearest"]
            require(a <= idx <= b and part and other and 0 <= delta <= 1.043
                    and abs(math.dist(pt, on)-delta) <= .0001, "实测最近点坐标或距离无效")
            if "靴" not in part:
                nearest.append(round(delta*1000, 1))
        count += len(poses)
    return dict(segments=len(choices), poses=count, facets=proof["triangles"],
                closestMm=min(nearest, default=None), commands=choices)


def check_round(owner, study, item, last):
    audit = data(owner, item.audit)
    report = file_at(owner, item.report, {".md"})
    raw = report.read_text("utf-8-sig").strip()
    match = re.fullmatch(r"---\s*\n(.+?)\n---\s*\n(.+)", raw, re.S)
    require(match, "缺独立复核结论或正文")
    header = yaml.safe_load(match[1])
    require(isinstance(header, dict) and header.get("status") == "complete"
            and header.get("level") == "environment" and header.get("role") == "validator"
            and header.get("work_unit_id") == study.space == audit["identity"]
            and header.get("worker_id") == report.parent.name
            and audit["report"] == item.report.sha256, "复核对象或原始报告不匹配")
    result = header.get("verdict")
    require((result in ("PASS", "FAIL") or (not last and result == "INCOMPLETE")) and isinstance(header.get("blockers"), list)
            and (result == "PASS") == (not header["blockers"]), "独立复核未完成或结论矛盾")
    thread = audit["thread"]
    require(isinstance(thread, str) and str(UUID(thread)) == thread and UUID(thread).int
            and audit["checkpoint"] == study.checkpoint.sha256, "会话或实机存档不符")
    require([f.sha256 for f in item.routes] == audit["walks"], "独立路线与会话记录不符")
    trace = data(owner, item.interaction)
    require(trace["thread"] == thread and trace["report"] == item.report.sha256
            and trace["independent"] is True and trace["baseline"]
            and trace["game"] == audit["game"] and len(trace["routes"]) == len(item.routes),
            "复核者的实机操作记录或结论不符")
    check_interaction(trace, item)
    commands, walks = set(), []
    left_room = False
    raw_walks = []
    for route, turn in zip(item.routes, trace["routes"], strict=True):
        keys = check_walk(owner, route)
        steps = data(owner, route)
        raw_walks.append(steps)
        require(turn["keys"] == list(keys) and turn["returned"] == [step["sha256"] for step in steps],
                "实机按键或回传帧与独立会话不匹配")
        commands.add(keys)
        if (steps[0]["map"] == INN_MAPS.get(study.space)
                and any(len({(s["x"], s["y"]) for s in steps if s["map"] == target}) >= 3
                        for target in INN_DESTINATIONS.get(study.space, ()))):
            left_room = True
        if last:
            # Only expose frames that were verified and seen in a current review.
            walks.append([dict(path=(Path(route.path).parent / frame["frame"]).as_posix(),
                               sha256=frame["sha256"], fileState="ready",
                               keys=keys[i-1] if i else "") for i, frame in enumerate(steps)])
    require(len(commands) == len(item.routes), "重复路线不能计作多次独立复走")
    base = Path(item.report.path).parent
    bundle = data(owner, File(path=(base / "bundle.json").as_posix(), sha256=audit["bundle"]))
    facts = file_at(owner, File(path=(base / "evidence.txt").as_posix(), sha256=audit["evidence"]), {".txt"})
    inputs = {(f["path"].replace("\\", "/"), f["sha256"]) for f in audit["inputs"]}
    require(bundle and {name.replace("\\", "/") for _, name in bundle} <= {p for p, _ in inputs},
            "独立复核对照材料未完整发送")
    retest = None
    if last and study.instance in {"yuhang", "yuhang_after"}:
        retest = check_retest(owner, study, base, trace, audit)
    if last:
        require(result == "PASS", "本版独立复核仍有阻断项")
        if study.space in INN_INTERIORS:
            require(len(commands) >= 4 and left_room, "须独立穿过门洞，实机核对客栈相邻空间")
        if study.space == "yuhang.loft":
            check_gallery_visits(raw_walks)
        required = [*study.comparisons.values(), *study.details.values(), *study.footage]
        require(all((f.path, f.sha256) in inputs for f in required)
                and set(study.viewFiles.values()) <= {value for _, value in inputs},
                "复核者未见本版完整五视图或工程对照图")
        require(study.project in facts.read_text("utf8"), "本轮未审当前工程")
    return thread, dict(verdict=result, routes=len(item.routes), response=item.response,
                        walks=walks, blockers=header["blockers"], retest=retest)


def check_grid(grid):
    """Replay the four PAL98 directions. Count each visited cell and each obstacle once."""
    moves = ((0, 1), (-1, 0), (0, -1), (1, 0))
    visits, obstacles = set(), set()
    last = None
    for origin, key, cell in grid["trace"]:
        require((last is None or last == origin) and type(key) is int and 0 <= key < 4,
                "实机探查路径中断或方向无效")
        dx, dy = moves[key]
        target = (origin[0]+dx, origin[1]+dy)
        visits.add(tuple(origin))
        if origin == cell:
            obstacles.add(target)
        else:
            require(target == tuple(cell), "实机方向与落脚点不符")
            visits.add(target)
        last = cell
    require(visits and not visits.intersection(obstacles)
            and len(visits) == len(grid["seen"]) and visits == set(map(tuple, grid["seen"]))
            and len(obstacles) == len(grid["blocked"]) and obstacles == set(map(tuple, grid["blocked"])),
            "实机路径未覆盖登记落点或阻挡点")
    return visits, obstacles


def inn_floor_map(study, record, tree):
    """Map the verified doorway coordinates to room centres in the same project."""
    card = study.space.split(".")[-1]
    if card not in {"loft", "hall"}:
        return None
    name = card + "_floor"
    view = record["views"][name]
    image = next(f for f in study.details.values() if Path(f.path).stem == name)
    require(image.sha256 == view["image"] and record["project"] == study.project,
            "楼层导航图与验收图不一致")
    markers = []
    upper = card == "loft"
    doors = {"west": "west", "middle": "middle", "bed": "bed"} if upper else {
        "lower": "lower", "annex": "annex", "sickbed": "sickbed", "store": "store",
        "kitchen": "turn", "hall": "entry",
    }
    for room, anchor in doors.items():
        start = "yuhang." + room
        neighbor = "yuhang." + {"hall": "inn", "lower": "kitchen"}.get(room, "loft" if upper else "hall")
        passages = [p for p in tree.passages if p.start == start and p.end == neighbor and p.kind == "门"]
        require(len(passages) == 1 and passages[0].evidence, "缺少楼层对应的实测门洞")
        x, y, _ = passages[0].startPoint
        u, v, _ = view["positions"][anchor]
        markers.append((room, u-x/view["span"], 1-v+y/(view["span"]*9/16)))
    ref = "landing" if upper else "entry"
    u, v, _ = view["positions"][ref]
    markers.append(("loft" if upper else "inn", u, 1.-v))
    require(all(.025 < x < .975 and .025 < y < .975 for _,x,y in markers),
            "客栈房间标记超出楼层图")
    return dict(level=2 if upper else 1, path=image.path, sha256=image.sha256, camera=card,
                pins=[dict(card=k,x=round(x,6),y=round(y,6),extension="yuhang."+k in INN_EXTENSION)
                      for k,x,y in markers])


def check_anchor_geometry(owner, study):
    """Bind every semantic label to the evaluated mesh in this instance."""
    measurement = study.measurements.anchorGeometry
    proof = data(owner, measurement)
    parent = Path(measurement.path).parent
    require(parent == Path(study.measurements.evaluation.path).parent
            and proof["project"] == study.project and proof["layout"] == study.layout,
            "锚点复测不属于本楼工程")
    path = parent / (study.instance + "_layout.json")
    layout = data(owner, File(path=path.as_posix(), sha256=study.layout))
    room = study.space.split(".")[-1]
    coords = layout[room]["anchors"]
    meshes = proof["anchors"][room]
    require(set(coords) == set(meshes) and len(coords) >= 6, "锚点与布局不全")
    overrides = {}
    for key, (name, *point) in coords.items():
        p = meshes[key]
        lo, hi, centre = p["lo"], p["hi"], p["centre"]
        require(name == p["name"] and p["origin"] == point and p["n"] >= 3
                and len(point) == len(lo) == len(hi) == len(centre) == 3
                and all(math.isfinite(a) and math.isfinite(b) and a <= b and abs((a+b)/2-c) < .000002
                        for a, b, c in zip(lo, hi, centre, strict=True)),
                "物件几何边界、原点或名称不符")
        gap = math.dist(point, [min(b, max(a, v)) for a, b, v in zip(lo, hi, point, strict=True)])
        require(abs(p["error"] - gap) < .000003, "物件到几何边界的偏移量不符")
        if gap > .05:
            corrected = proof["overrides"][room][key]
            require(corrected[0] == name and math.dist(corrected[1:], centre) < .000013,
                    "外置原点须采用本物件几何中心定位")
            overrides[key] = corrected
    require(proof["overrides"].get(room, {}) == overrides, "存在未核验的坐标修正")
    return dict(anchorCount=len(coords), correctedCount=len(overrides))


def check_measurements(owner, study):
    measured = study.measurements
    grid = data(owner, measured.survey)
    scene = data(owner, measured.evaluation)
    require(scene["site"] == study.instance and scene["project"] == study.project and scene["layout"] == study.layout
            and not scene["issues"], "空间机检未通过或版本不符")
    room = scene[measured.section] if measured.section else scene
    points, blocked = check_grid(grid)
    edges = sum((x+1, y) in points for x, y in points) + sum((x, y+1) in points for x, y in points)
    require(points and edges and not points.intersection(blocked) and grid["trace"]
            and measured.survey.sha256 == room["grid"]
            and (len(points), edges, len(blocked)) == (room["standing"], room["neighbours"], room["blocked"])
            and not any(room.get(k) for k in ("hits", "missed", "gaps", "obstructions", "floor_issues", "narrow")),
            "可达范围、阻挡点或通行记录不符")
    result = dict(standing=len(points), routes=edges, blocked=len(blocked))
    if study.space in SHAFT_ROOMS:
        require(measured.fixtures and measured.slot and "narrow" in room, "缺少陈设、同机位暗板或通行余量复测")
        fixtures = data(owner, measured.fixtures)
        result.update(check_inn_details(study, scene, room, fixtures))
        slot = data(owner, measured.slot)
        result.update(check_hatch_views(study, slot))
        require("cap" in slot, "缺少暗板与杆顶逐度往复测量")
        result.update(check_cap(slot["stem"], slot["cap"]))
        if study.space == "yuhang.bed":
            require(measured.insert and set(INN_HATCH_VIEWS) <= set(study.details),
                    "缺少游戏同向和床脚近景两组暗板开合复测")
            check_hatch_framing(study, data(owner, measured.insert))
            result["hatchCloseups"] = len(INN_HATCH_VIEWS)
        if study.space == "yuhang.store":
            result.update(check_jar_groups(fixtures, room))
    if study.space == "yuhang.sickbed":
        require(measured.blocking and measured.resting and not measured.section and grid["map"] == 3
                and grid["sha"] == study.checkpoint.sha256,
                "缺少病房实机存档、等身排演或卧姿检查")
        result.update(check_blocking(study, data(owner, measured.blocking), room, points))
        result.update(check_resting(study, data(owner, measured.resting)))
    if study.space in INN_INTERIORS:
        if study.space not in SHAFT_ROOMS:
            require(not measured.section and grid["map"] == INN_MAPS[study.space]
                    and grid["sha"] == study.checkpoint.sha256, "复测地图或存档与房间不符")
            result.update(check_projection(study, room, points))
        if study.space in INN_EXTENSION:
            result["adjacentOnly"] = True
        require(measured.sections and not study.footage, "余杭客栈应独立提交整楼剖面和资产材料")
        result.update(check_sections(study, data(owner, measured.sections)))
        require(measured.anchorGeometry, "未复核物件锚点与实际几何")
        result.update(check_anchor_geometry(owner, study))
        if study.space in {"yuhang.bed", "yuhang.loft", "yuhang.west"}:
            require(measured.leaves, "缺少二层活动门扇及北廊净距复测")
            result.update(check_door_opening(study, data(owner, measured.leaves)))
        if study.space in {"yuhang.inn", "yuhang.hall", "yuhang.loft"}:
            require(measured.dressing, "缺少大堂中席和院落实测")
            result.update(check_inn_state(study, data(owner, measured.dressing)))
        require(measured.traversal and measured.visibility and measured.envelope,
                "缺少本版整楼通行、机位、俯视切面或灯具越界复测")
        result.update(check_inn_envelope(study, data(owner, measured.envelope)))
        if study.space != "yuhang.sickbed":
            require(measured.rehearsal, "缺少本版穿衣等身替身复测")
            rehearsal = data(owner, measured.rehearsal)
            result.update(check_dressed_routes(study, rehearsal))
            if study.space == "yuhang.inn":
                require(measured.exteriorWalk, "缺少院落出入口及横街复测")
                result.update(check_branch(study, data(owner, measured.exteriorWalk)))
            if study.space == "yuhang.middle":
                require(measured.middlePass and measured.middleEdge, "缺少中客房进出双向与岔口转身复测")
                passes = data(owner, measured.middlePass)
                result.update(check_middle_pass(study, passes, rehearsal))
                result.update(check_middle_edge(study, data(owner, measured.middleEdge), passes))
            if study.space == "yuhang.west":
                require(measured.northWall, "缺少西间床头双窗的四向核对")
                result.update(check_north_wall(study, data(owner, measured.northWall)))
            if study.space == "yuhang.loft":
                require(measured.gallery, "缺少上楼和回廊端盘排演")
                adjacent = {k: data(owner, v) for k, v in measured.neighbourRoutes.items()}
                result.update(check_gallery(study, data(owner, measured.gallery), rehearsal,
                                            data(owner, measured.traversal), adjacent))
            if study.space in {"yuhang.west", "yuhang.loft"}:
                require(measured.gallery, "缺少端盘净距测量")
                result.update(check_gallery_spacing(data(owner, measured.gallery)))
                mates = dict(measured.neighbourRoutes)
                mates[study.space.rsplit(".", 1)[-1]] = measured.rehearsal
                require(measured.gallery and set(mates) == {"loft", "west", "middle", "bed"},
                        "缺少西间经北廊到梯头的双向端盘排演")
                mates["through"] = measured.traversal
                result.update(check_west_route(study, data(owner, measured.gallery),
                                               data(owner, mates["loft"]), mates))
            if study.space == "yuhang.hall":
                require(measured.counter, "缺少柜道净宽、绕柜和账册复测")
                result.update(check_register(study, data(owner, measured.counter), rehearsal))
            if study.space == "yuhang.kitchen":
                require(measured.carrying and measured.kitchenDetail, "缺少托盘走位与灶前探手复测")
                carry = data(owner, measured.carrying)
                result.update(check_carrying(study, carry, rehearsal))
                result.update(check_kitchen_detail(study, data(owner, measured.kitchenDetail), carry))
        result.update(check_traversal(study, data(owner, measured.traversal)))
        result.update(check_visibility(study, data(owner, measured.visibility)))
    if "hatch" in scene and scene["hatch"]:
        require(measured.clearance, "存在活动暗板，须核对人物和开合净空")
    if measured.clearance:
        c = data(owner, measured.clearance)
        h = scene["hatch"]
        sweep = h["sweep"]["samples"]
        require(c["project"] == study.project and c["instance"] == study.instance
                and c["poses"] > 0 and c["samples"] >= c["poses"]
                and c["samples"] == sum(c["by"].values()) == sum(c["phases"].values())
                and not c["contactErrors"] and not c["examples"] and c["landing"]
                and all(v[-1] for v in c["landing"]) and not h["swept"] and not h["obstacles"]
                and len(sweep) > 2 and sweep[0]["angle"] == sweep[-1]["angle"] == 0
                and h["closed"] and h["opened"] and h["opened"][1] > h["closed"][1]
                and max(abs(row["angle"]) for row in sweep) > 0
                and all(not row["intersections"] for row in sweep), "暗口或动作净空检查有缺项")
        result.update(contactPoses=c["poses"], samples=c["samples"], opening=len(sweep))
    return result


def check_projection(study, room, points):
    """Keep door-to-furniture correspondences ordered even in a nonuniform stage adaptation."""
    floor = 3.6 if study.space in {"yuhang.loft", "yuhang.west", "yuhang.middle"} else 0.
    coords = {tuple(p): v for p, v in room["points"]}
    require(room["space"] == INN_EXTENSION.get(study.space, study.space) and len(coords) == len(room["points"])
            and set(coords) == points and all(len(v) == 3 and all(map(math.isfinite, v))
            and abs(v[2]-floor) < .01 for v in coords.values()), "实机映射楼层、房间或落点有误")
    expected = len(points)
    for (u, v), p in coords.items():
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            q = coords.get((u+dx, v+dy))
            if q is None:
                continue
            east, north = q[0] - p[0], q[1] - p[1]
            require(east*dx - north*dy > 0, "相邻实机落点在布景上反向或重合")
            if dx > 0 or dy > 0:
                expected += math.ceil(math.dist(p, q)/.055) - 1
            r = coords.get((u+dy, v-dx))
            if r is not None:
                require(east*(r[1]-p[1]) - north*(r[0]-p[0]) > 0, "实机格点在布景上折叠")
    gap = room["min_distance"][0]
    require(room["samples"] == expected and room["min_radius"] >= .18 and room["buffer"] >= .025
            and math.isfinite(gap) and gap >= room["min_radius"] + room["buffer"] - .00001,
            "实机路线未逐段采样或通行余量不足")
    return dict(routeSamples=expected, clearanceMm=round(gap*1000))


def check_cap(stem, cap):
    """Check the rim and centre of the actual climbing pole, not just its floor footprint."""
    tests = cap["checks"]
    require(math.dist(cap["center"], (2.395, 5.987, -.125)) < .001
            and abs(sum(stem)/2-cap["center"][0]) < .0005
            and cap["rim"] >= 36 and cap["points"] >= cap["rim"]*9+1,
            "杆顶测量与独杆位置或取样范围不符")
    require([step[0] for step in tests] == [*range(89), *range(87, -1, -1)]
            and tests == tests[::-1], "杆顶与暗板开合逐度测量缺失或回程不符")
    last = 0
    for deg, near, ray in tests[:89]:
        require(.03 <= near <= .18 and last < near <= last + (.032 if not deg else .006)
                and (near <= ray <= .9 if deg <= 78 and isinstance(ray, (float, int)) else
                     deg > 78 and ray is None), "盖板与竖杆交叠或间隙记录不符")
        last = near
    require(abs(tests[0][1]-.031) < .001 and abs(tests[0][2]-.077) < .001
            and abs(tests[44][1]-.11843) < .001 and abs(tests[88][1]-.16788) < .001,
            "杆顶与板件未按实测距离分离")
    return dict(poleGapMm=round(min(t[1] for t in tests)*1000, 1),
                poleSweep=len(tests), poleSamples=cap["points"]*len(tests))


INSERT_VIEWS = {
    "接戏近景 · 合板": "cut", "接戏近景 · 开板": "cut_open",
    "游戏同向 · 合板": "story", "游戏同向 · 开板": "story_open",
}
INN_HATCH_VIEWS = {n.replace("接戏近景", "床脚近景"): k for n,k in INSERT_VIEWS.items()}
INSERT_PHOTOS = ("写实空镜 · 开板", "写实空镜 · 合板")
INSERT_WALK = {"实机 · 触发前": 0, "实机 · 开启": 3, "实机 · 人物退开": 20}
INSERT_TITLES = set(INSERT_VIEWS) | set(INSERT_PHOTOS) | set(INSERT_WALK)


def check_hatch_framing(study, report):
    """Test both cut-ins and the original southeast view on the exact project."""
    if __package__:
        from .inn_hatch import CAMERAS, ORIGIN
    else:
        from inn_hatch import CAMERAS, ORIGIN
    rig = Path(__file__).with_name("inn_hatch.py").read_bytes()
    require(report["project"] == study.project and report["layout"] == study.layout
            and report["rig"] == hashlib.sha256(rig).hexdigest(), "近景布光或主工程已变化")
    require(set(report["framing"]) == set(CAMERAS)
            and report["images"] == {k: study.details[n].sha256 for n, k in (
                INN_HATCH_VIEWS if set(INN_HATCH_VIEWS) <= set(study.details) else INSERT_VIEWS).items()},
            "游戏同向与床脚近景图不全或开合状态不符")
    for key, (eye, target, lens) in CAMERAS.items():
        raw = report["framing"][key]
        look = [(t-e)/math.dist(target, eye) for t, e in zip(target, eye)]
        require(math.dist(raw["eye"], [x+y for x, y in zip(ORIGIN, eye)]) < .001
                and abs(raw["lens"]-lens) < .001 and math.dist(raw["axis"], look) < .0001,
                "暗板机位的方向、位置或焦段错误")
        closed, opened = raw["frames"]
        a, b = closed["points"], opened["points"]
        require(closed["angle"] == 0 and opened["angle"] == 88 and len(a) == len(b) == 6
                and all(math.dist(x[:2], y[:2]) < .0001 and .01 < x[0] < .99
                        and .01 < x[1] < .99 for x,y in zip(a, b))
                and a[0][2] == a[1][2] == "暗板 · 提起（X 轴 −88°）"
                and .15 < a[0][3] < .32 and 0 <= a[1][3] < .001
                and b[0][2] == "卧 · 独杆" and 0 <= b[0][3] < .001 and b[1][2:] == ["", 0]
                and .53 < b[4][0]-b[2][0] < .80 and .48 < b[3][1]-b[5][1] < .85
                and b[5][1] < .1 and b[2][0] < b[0][0] < b[4][0],
                "同机位开合、洞口范围或独杆遮挡不符")


def check_hatch_insert(owner, study, record):
    if __package__:
        from .asset_registry import check_photo_receipt
    else:
        from asset_registry import check_photo_receipt
    require(set(record["details"]) == INSERT_TITLES and INSERT_TITLES <= set(study.details)
            and all(File.model_validate(v) == study.details[k] for k, v in record["details"].items()),
            "缺少本版暗口定装、实机开合或近景对照")
    check_hatch_framing(study, data(owner, File.model_validate(record["rays"])))
    movie = File.model_validate(record["alignment"])
    film = data(owner, movie)
    require(any(i.alignment == movie for i in study.footage), "未附暗口镜头原片")
    sheet = data(owner, File.model_validate(record["edit"]))
    shots = [{k: shot[k] for k in ("id", "start", "end")} for shot in sheet["shots"][41:46]]
    require(sheet["sha"] == film["source"]["sha256"] and sheet["id"] == "s1"
            and shots == record["shots"] and [i["id"] for i in shots] == [f"st{n}" for n in range(42,47)]
            and len(film["matches"]) == 16 and all(
                any(shot["start"] <= x["frame"] < shot["end"] for x in film["matches"]) for shot in shots),
            "暗口接戏镜头、帧号或影片版本不符")
    walk = data(owner, File.model_validate(record["trace"]))
    require(all(walk[i]["sha256"] == study.details[t].sha256 and walk[i]["map"] == 2
                for t, i in INSERT_WALK.items()) and walk[0]["u"] == walk[3]["u"] == 60
            and walk[0]["v"] == walk[3]["v"] == -25 and walk[20]["v"] == -23,
            "触发前、开启与退开后的原始帧对照不全")
    first, exposed, hidden = record["photos"]
    require(File.model_validate(exposed["file"]) == study.details[INSERT_PHOTOS[0]]
            and File.model_validate(hidden["file"]) == study.details[INSERT_PHOTOS[1]]
            and len(first["refs"]) == 2 and first["refs"][1]["sha256"] == study.viewFiles["正向"]
            and len(exposed["refs"]) == 3 and exposed["refs"][0] == first["file"]
            and hidden["refs"] == [exposed["file"]]
            and [Path(q["path"]).name for q in [first["refs"][0], *exposed["refs"][1:]]] ==
                ["hatch_2752.png", "hatch_2820.png", "hatch_3008.png"],
            "接戏空镜未使用本版定装、原片与同机位开合对照")
    for row in record["photos"]:
        item = File.model_validate(row["file"])
        path = file_at(owner, item, {".png"})
        sources = [File.model_validate(x) for x in row["refs"]]
        for ref in sources:
            file_at(owner, ref, {".png"})
        width, height = row["width"], row["height"]
        require(width >= 1280 and height >= 720 and abs(width/height-16/9) < .01, "接戏空镜分辨率或比例不符")
        check_photo_receipt(path, "接戏空镜", item.sha256, row["requestId"], width, height,
                            [r.sha256 for r in sources])
    return dict(insertFrames=len(film["matches"]), insertShots=len(shots), insertViews=len(INSERT_VIEWS))


def check_hatch_views(study, record):
    """Verify the measured gap in a fixed overhead projection and a second approach view."""
    require((record["site"], record["project"], record["layout"]) ==
            (study.instance, study.project, study.layout), "暗板复测版本不符")
    images = [f for f in study.details.values() if Path(f.path).stem in HATCH_VIEWS]
    require({Path(f.path).stem for f in images} == HATCH_VIEWS
            and all(Path(f.path).parent.name == "slot_" + study.instance for f in images)
            and len(images) == len({f.sha256 for f in images}) == len(HATCH_VIEWS),
            "床边暗板的同轴开合、过口与房内视角不全或重复")
    left, right = record["hole"]
    bed, legs = record["bed"], record["legs"]
    gap = left - bed[1]
    require(math.dist(record["origin"], (5, -.5, 3.6)) < .001 and math.dist((left, right), (2.3, 3.2)) < .001
            and 2 < bed[1] - bed[0] < 2.1 and bed[0] <= legs[0] < legs[1] <= bed[1]
            and .049 <= gap <= .051 and left < record["stem"][0] < record["stem"][1] < left + .16,
            "床脚、独杆、洞口间距不符")
    views = record["views"]
    require(set(views) == set(HATCH_STATES), "缺少同机位暗板复测")
    margins = []
    for i, label in enumerate(HATCH_STATES):
        row = views[label]
        a, b = row["plate"]
        margin = a - bed[1]
        require(row["angle"] == min(44*i, 88) and row["actor"] == (i-3 if i >= 3 else None)
                and math.dist(row["camera"], (6.8, 5.098, 5.94)) < .001
                and math.dist(row["axis"], (0, 0, -1)) < .0001
                and abs(row["width"] - 3.4) < .001 and left < a < b < right and b-a > .88
                and .053 < margin < .056 and abs(margin - row["separation"]) < .00001
                and abs(row["index"] - margin/row["width"]*1232) < .01,
                f"暗板角度、机位或板缝复算不符 {label}")
        margins.append(margin)
    require(len(record["poses"]) == len(record["tests"]) == 3, "缺少过口姿态")
    for i, (pose, test) in enumerate(zip(record["poses"], record["tests"])):
        label, x, y, z, angle = pose
        low, high = test["visible"]
        require(label == test["phase"] == HATCH_STATES[i+3]
                and test["vertices"] >= 1300 and test["contact"] == []
                and len(low) == len(high) == 2
                and all(.018 < a < b < .982 for a, b in zip(low, high))
                and 2.65 < x < 2.85 and (5.5 < y < 5.7 if i < 2 else 4.6 < y < 4.9)
                and abs(z - (-1.178, -.903, .003)[i]) < .01
                and abs(angle - (2.356 if i == 0 else 4.712)) < .01,
                "等身体积过口复测有穿插或姿态错误")
    return dict(floorGapMm=round(gap*1000), panelGapMm=round(min(margins)*1000, 1),
                hatchViews=len(images), hatchPoses=len(record["poses"]))


def check_gallery(study, record, rehearsal, traversal, adjacent):
    """A stair can be clear at eye height while a boot misses a tread. Check both."""
    sources = {key: value.sha256 for key, value in study.measurements.neighbourRoutes.items()}
    sources.update(loft=study.measurements.rehearsal.sha256, through=study.measurements.traversal.sha256)
    require((record["site"], record["space"], record["project"], record["layout"]) ==
            (study.instance, study.space, study.project, study.layout)
            and record["sources"] == sources and record["prototype"] == rehearsal["prototype"]
            and not record["contacts"] and record["tray"] == .448,
            "回廊端盘与楼梯复测未绑定本版、路线有接触或托盘尺寸不符")
    doors = {"west": -7.59, "middle": .355, "bed": 7.75}
    tests = record["tests"]
    require(set(adjacent) == doors.keys() and set(tests) == {*doors, "loft", "stairs"},
            "缺少回廊三门、楼梯或本层端盘路线")
    for card, seq in tests.items():
        require(seq and all(i == k and count >= 1600 and hits == 0 for k, (i, count, hits) in enumerate(seq)),
                f"端盘等身采样漏项或触碰布景 {card}")
    require(len(tests["loft"]) == rehearsal["poses"] >= 500, "未沿回廊全程复核托盘")
    for label, door in doors.items():
        actor = adjacent[label]
        require((actor["site"], actor["space"], actor["project"], actor["layout"], actor["prototype"]) ==
                (study.instance, "yuhang."+label, study.project, study.layout, record["prototype"])
                and not actor["ground"] and not actor["intersections"], "门内相邻房间替身与本版不符")
        steps = actor["trace"][:len(tests[label])]
        require(len(steps) == len(tests[label]) and steps[0][3] < -1.2 and steps[-1][3] > .5
                and all(abs(p[2]-door) < .01 and abs(p[4]-3.6) < .078
                        and abs(p[5]-math.pi/2) < .001 for p in steps)
                and all(0 <= b[3]-a[3] < .073 for a, b in zip(steps, steps[1:])),
                f"跨门路线漏检、门位或楼层不符 {label}")
    stairs = traversal["measurements"]["上楼梯"]["steps"]
    expected = {(i, direction, lead, phase) for i in range(21) for direction in (-1, 1)
                for lead in (-1, 1) for phase in (.36, .5, .64)}
    poses = record["footfalls"]
    require(len(stairs) == 22 and len(poses) == len(expected) == len(tests["stairs"])
            and {(p["step"], p["direction"], p["lead"], p["phase"]) for p in poses} == expected,
            "楼梯须上行、下行、左右起步各测重心转移")
    for pose in poses:
        j, sign, leading, alpha = (pose[k] for k in ("step", "direction", "lead", "phase"))
        prior, nxt = (j, j+1) if sign == 1 else (j+1, j)
        soles = pose["shoes"]
        require(len(soles) == 2 and pose["clear"] > .18 and pose["ceiling"], "楼梯头顶余量或鞋底资料不够")
        for side, sample in zip((-1, 1), soles, strict=True):
            ind = nxt if side == leading else prior
            (x, y, z), surface = stairs[ind]
            z0, z1 = sample["range"]
            require(sample["index"] == ind and sample["count"] >= 12 and surface in sample["names"]
                    and 0 <= z1-z0 <= .02 and abs(z0-z) <= .018 and abs(z1+.002-sample["level"]) <= .0001
                    and abs(sample["x"]-x-.056*sign) < .00001 and abs(sample["y"]-y+.127*sign*side) < .00001,
                    "楼梯漏踩、悬足、穿插或鞋底超出指定踏步")
        start, stop = soles if leading == 1 else soles[::-1]
        expected_x = (1-alpha)*start["x"] + alpha*stop["x"]
        expected_z = min(a["level"] for a in soles)-.024
        require(math.dist(pose["origin"], (expected_x, -2.835, expected_z)) < .0001
                and abs(pose["head"][2] - expected_z - 1.77) < .002, "楼梯重心或身高与落脚不符")
    views = record["views"]
    require(set(views) == set(GALLERY_POSES)
            and {"loft_block" + tag for tag in views} <= {Path(f.path).stem for f in study.details.values()},
            "缺少三间房门、转角或楼梯的端盘对照")
    for key, view in views.items():
        group, idx = view["origin"], view["index"]
        check_actor_sight(view, key)
        require(group in tests and type(idx) is int and 0 <= idx < len(tests[group]), "端盘排演索引超界")
        if key in doors:
            require(key == group and abs(adjacent[group]["trace"][idx][3]+.5) < .05,
                    f"跨门姿态未经过门槛 {key}")
        elif key in ("turn", "landing"):
            y = -1.237 if key == "turn" else -2.834
            require(group == "loft" and math.dist(rehearsal["trace"][idx][2:4], (-9.204, y)) < .05,
                    "缺少转角或栏头站点")
        else:
            point = {"lower": (0, 1), "stair": (9, 1), "descend": (12, -1), "upper": (19, 1)}[key]
            require(group == "stairs" and (poses[idx]["step"], poses[idx]["direction"]) == point,
                    f"踏步机位方向或脚位不符 {key}")
    return dict(galleryLoaded=len(tests["loft"]), gallerySills=sum(len(tests[key]) for key in doors),
                stairPoses=len(poses), crownMm=round(min(p["clear"] for p in poses)*1000))


def check_inn_state(study, record):
    """Match props to the selected set and verify the courtyard sightlines."""
    require(record["project"] == study.project and record["instance"] == study.instance
            and record["layout"] == study.layout, "中席或院落测量对应其他工程")
    if study.space == "yuhang.inn":
        return check_court(study, record)
    after = study.instance == "yuhang_after"
    require(study.instance in {"yuhang", "yuhang_after"} and study.space in {"yuhang.hall", "yuhang.loft"},
            "中席复测不适用于其他空间")
    surface = record["table"]
    props = list(record["props"])
    expected = [("中席白壶", 1.786, -6.204), ("中席茶杯", 2.015, -6.03),
                ("中席茶杯", 1.479, -6), ("中席茶杯", 1.993, -6.4)]
    expected.extend([("翻茶杯", 1.345, -6.29), ("泼茶", 1.465, -6.454)]
                    if after else [("中席茶杯", 1.511, -6.363)])
    require(abs(surface-.811) < .001 and len(props) == len(expected), "中席器物数目或桌面高度不符")
    for label, x, y in expected:
        rows = [a for a in props if a["name"] == label and len(a["at"]) == 3
                and math.dist(a["at"][:2], (x, y)) < .012]
        require(len(rows) == 1, f"中席{label}缺失、重复或摆位改变")
        p = rows[0]
        expected_height = surface + (.002 if label == "泼茶" else 0.)
        require(abs(p["minZ"]-expected_height) <= .0005
                and abs(p["at"][2]-(surface+.022087 if label == "翻茶杯" else expected_height)) < .001
                and p["contacts"] >= (2 if label == "翻茶杯" else 3)
                and .045 < p["span"] < .34, f"中席{label}未贴实桌面")
        if label == "翻茶杯":
            require(abs(p["span"]-.074706) < .001, "翻茶杯的杯沿与底圈未共同落桌")
    benches = [(1.728, -5.276), (2.747, -6.204), (.709, -6.204),
               (2.316279, -7.75307) if after else (1.728, -7.132)]
    require(len(record["seats"]) == 4, "中席四凳不齐")
    for i, xy in enumerate(benches):
        rows = [p for p in record["seats"] if len(p["at"]) == 3 and math.dist(p["at"][:2], xy) < .012]
        require(len(rows) == 1, "中席板凳位置不符")
        q = rows[0]
        fallen = after and i == 3
        require(len(q["normal"]) == 3 and math.dist(q["normal"],
                (.352274, -.935897, 0.) if fallen else (0., 0., 1.)) < .002
                and abs(q["at"][2]-(.1425 if fallen else .43)) < .001
                and abs(q["lo"]-(0. if fallen else .3995)) < .001
                and abs(q["hi"]-(.285 if fallen else .4605)) < .001, "板凳翻倒姿态或落地高度不符")
    return dict(tableCups=4, cupsDown=int(after), seatsDown=int(after))


def check_court(study, record):
    """Verify the actual well, washing tub, return entrance and adjoining lane."""
    require(study.instance == "yuhang", "院落不属于余杭客栈常态")
    if "cutSource" in record:  # Verify a historical receipt only when explicitly supplied.
        cut = record["cutSource"]
        require(cut["frame"] == 8169 and cut["sec"] == 340.375 and
                any(f.sha256 == cut["sheet"] and f.alignment.sha256 == cut["alignment"]
                    for f in study.footage), "院门回拍缺少同版外景对照")
    yard = record["yard"]
    expected = {"井心": (-.72, -20.731, .205), "蓝布洗衣盆": (.715, -20.953, .344),
                "蓝灰搭布": (.781, -20.567, .436), "红晒布": (1.229, -24.953, 1.476),
                "蓝晒布": (.119, -24.954, 1.528), "对门正中": (3.458, -26.728, 1.408),
                "巷口西墙": (-4.428, -31.364, 1.268)}
    require(expected.keys() == yard.keys() and len({x["object"] for x in yard.values()}) == len(yard),
            "院落陈设遗漏或重复")
    for name, xyz in expected.items():
        item = yard[name]
        require(all(len(item[k]) == 3 and all(math.isfinite(t) for t in item[k])
                    for k in ("origin", "lo", "hi", "center"))
                and math.dist(xyz, item["center"]) < .055
                and all(l <= c <= h for l, c, h in zip(item["lo"], item["center"], item["hi"])),
                f"院落实物与布局不符 {name}")
    tub, fabric = yard["蓝布洗衣盆"], yard["蓝灰搭布"]
    require(abs(tub["lo"][2]) < .01 and .54 < tub["hi"][2] < .59
            and fabric["lo"][2] < .25 and fabric["hi"][1] > tub["hi"][1]
            and tub["hi"][2] <= fabric["hi"][2] < tub["hi"][2]+.08, "洗衣盆与搭布位置不符")
    rays = record["placement"]
    require(set(rays) == {"cut", "street", "lane", "bend"} and
            {"inn_"+name for name in rays} <= {Path(f.path).stem for f in study.details.values()},
            "缺少院门、巷口或反向机位")
    targets = {"井沿": (.805, .609), "井底": (.805, .735), "左檐": (.378, .248),
               "右檐": (.793, .243), "对面门": (.555, .378), "门下缘": (.555, .55),
               "晾衣": (.702, .416), "大缸": (.385, .463), "巷口": (.84, .392), "脊线": (.596, .132)}
    errors = []
    for name, (x, y) in targets.items():
        u, v, hit, gap = rays["cut"][name]
        require(abs(u-x) <= .03 and abs(v-y) <= .05 and math.isfinite(gap)
                and 0 <= gap < 1 and (not hit or hit.split(".")[0] in {
                    "汲水桶", "叠砌井砖", "对街门心棂", "小屋踏石", "大陶缸", "弧形小脊"}),
                f"院落位置偏离定装或有遮挡 {name}")
        errors.append((abs(u-x), abs(v-y)))
    visible = {"cut": ("巷口", "巷里", "巷弯"), "lane": ("巷口", "巷里", "巷弯"),
               "street": ("巷口", "巷外"), "bend": ("巷弯",)}
    for camera, landmarks in visible.items():
        for tag in landmarks:
            u, v, hit, gap = rays[camera][tag]
            require(.05 <= u <= .95 and .05 <= v <= .95 and hit == "" and gap == 0,
                    f"巷道视线被遮挡 {camera} {tag}")
    return dict(courtAnchors=len(errors), laneRays=sum(map(len, visible.values())),
                courtXPercent=round(max(t[0] for t in errors)*100, 2),
                courtYPercent=round(max(t[1] for t in errors)*100, 2))


def check_register(study, record, rehearsal):
    """The desk must be reachable from the hall. Verify aisle, prop order, reach and sightlines."""
    require((record["site"], record["space"], record["project"], record["layout"], record["source"]) ==
            (study.instance, study.space, study.project, study.layout, study.measurements.rehearsal.sha256),
            "柜台复测与本版工程或大堂路线不符")
    trace = rehearsal["trace"]
    indexes = [i for i, p in enumerate(trace) if p[0] == "柜面绕到柜台后"]
    require(len(indexes) >= 100 and indexes == record["walk"] == list(range(indexes[0], indexes[-1]+1))
            and sum(trace[i][1] == "回身" for i in indexes) == record["turns"] >= 12,
            "绕柜路线不连续或缺转身")
    objects = record["objects"]
    desk = objects["柜台"]
    left = objects["廊口方箱"]
    centers = [objects[n]["middle"] for n in ("果盘", "浅口盘", "账卷", "算盘", "柜上蓝巾", "柜角盆栽")]
    require(all(.22 < b[0]-a[0] < .7 for a, b in zip(centers, centers[1:]))
            and all(desk["low"][0] < x < desk["high"][0] and desk["low"][1] < y < desk["high"][1]
                    and .89 <= z < 1.25 for x, y, z in centers), "柜上六件道具次序或位置错误")
    heights = [.12, .399, .523, .737, .962, 1.013, 1.267, 1.51, 1.759]
    probes = record["probes"]
    require(len(probes) == 13*len(heights), "绕柜入口取样不足")
    for i, row in enumerate(probes):
        faces = row["faces"]
        require(row["h"] == heights[i % len(heights)] and abs(row["y"]+9.30+.081*(i//len(heights))) < .0001
                and len(faces) == 2 and all(.26 < f[0] <= 1.88 for f in faces)
                and abs(sum(f[0] for f in faces)-row["w"]) <= .00001 and row["w"] >= .65,
                "绕柜通道太窄或取样位置不符")
    narrowest = min(probes, key=lambda r: r["w"])
    require([n for dist, n in narrowest["faces"]] == [left["name"], desk["name"]]
            and abs(desk["low"][0]-left["high"][0]-narrowest["w"]) < .001, "柜身与方箱间的净距不符")
    reach = record["reach"]
    require(len(reach) == 24 and all(not p["contacts"] and abs(p["lean"]-.68*i/23) < .0001
                                     and .01 < p["gap"] <= .25 for i, p in enumerate(reach))
            and all(0 < b["tip"][1]-a["tip"][1] < .025 and b["gap"] < a["gap"]
                    for a, b in zip(reach, reach[1:])) and reach[-1]["hit"].split(".")[0] == "旧册"
            and math.dist(reach[-1]["tip"][:2], centers[2][:2]) < .115 and reach[-1]["gap"] <= .10
            and math.dist(reach[0]["origin"], trace[indexes[-1]][2:4]) < .02,
            "探手未对准账册、姿态不连续或衣物穿插")
    views = record["views"]
    require(set(views) == set(COUNTER_POSES)
            and {"hall_register_" + key for key in views} <= {Path(f.path).stem for f in study.details.values()},
            "缺少绕柜、转身或探手的静态对照")
    points = [(-4.27, -8.56), (-5.1, -9.88), (-4.54, -11.33), (-3.60, -10.66)]
    previous = -1
    for i, key in enumerate(COUNTER_POSES):
        view = views[key]
        ind = view["index"]
        if i < 4:
            require(ind in indexes and ind > previous and math.dist(trace[ind][2:4], points[i]) < .07,
                    "绕柜机位先后或站位不符")
            previous = ind
        else:
            require(ind is None and (view["eye"][1] > -9.2 if i == 4 else view["eye"][1] < -10.7),
                    "账册须从柜台两侧反拍")
        check_actor_sight(view, key)
    return dict(registerPoses=len(indexes), registerReach=len(reach), registerGapMm=round(narrowest["w"]*1000),
                registerHandMm=round(reach[-1]["gap"]*1000))


def check_middle_pass(study, record, rehearsal):
    """Test the same corridor in both directions, including a full turn at the junction."""
    require((record["site"], record["project"], record["layout"], record["source"]) ==
            (study.instance, study.project, study.layout, study.measurements.rehearsal.sha256)
            and not record["contacts"], "中客房双向试走与当前工程、路线不符或有穿插")
    trace = rehearsal["trace"]
    require(len(trace) >= 171 and math.dist(trace[0][2:4], (.355, -1.24)) < .01,
            "门外北廊起点不符")
    expected = {}
    for action, indices, angle in (("入房", range(len(trace)), 0),
                                   ("退场", reversed(range(len(trace))), math.pi)):
        for i in indices:
            _, _, x, y, _, yaw, step = trace[i]
            expected[action, i] = (x, y, yaw + angle, step)
    for j in range(49):
        expected["转身", -1-j] = (*trace[0][2:4], j*math.pi/24, 0)
    for label, sign in (("岔口向西", -1), ("岔口向东", 1)):
        for j in range(28):
            expected[label, -1-j] = (.355+sign*j*.06, -1.246, math.pi if sign == -1 else 0,
                                      .119*math.sin(j*.442))
    rows = record["measurements"]
    require(len(rows) == len(record["feet"]) == len(expected), "进退、转身或岔口走位有缺样")
    feet_at = {}
    for key, row, feet in zip(expected, rows, record["feet"], strict=True):
        action, index, vertices, collisions, x, y, z, yaw, step = row
        require((action, index) == key and vertices >= 1304 and collisions == 0
                and math.dist((x, y, yaw, step), expected[key]) < .00001, "双向走位错序或碰撞")
        require(len(feet) == 2 and all(3.55 <= floor < level <= 3.65 and .0024 <= level-floor < .091
                and 1 <= touches <= count == 25 for floor, level, touches, count in feet)
                and abs(feet[0][1]-feet[1][1]) < .045
                and abs(z+.018-min(foot[1] for foot in feet)) < .00001, "靴底或靴尖在门槛处缺乏支撑")
        feet_at[key] = z
    gap = record["nearest"]
    require(set(gap) == {"手", "袖", "肘", "肩"} and all(.10 <= x <= .4 for x in gap.values()),
            "上肢余量不足或未测")
    shots = {"threshold": ("入房", 12), "chair": ("入房", 78), "turn": ("入房", 102),
             "bedside": ("入房", 153), "out": ("退场", 27), "junction": ("转身", -31)}
    stills = {Path(f.path).stem for f in study.details.values()}
    require(set(record["views"]) == {"middle_pose"+k for k in shots} <= stills and "loft_blockmiddle" in stills,
            "缺少过槛、桌边、退场或廊口参照")
    for shot, key in shots.items():
        camera = record["views"]["middle_pose"+shot]
        aim = (*expected[key][:2], feet_at[key]+.915)
        require((camera["action"], camera["i"]) == key and math.dist(camera["aim"], aim) < .001
                and len(camera["frames"]) == 3 and all(not hit and .01 < u < .99 and .01 < v < .99 and z > 0
                    for (u, v, z), hit in camera["frames"]), f"头脚出框、被挡或未对应动作 {shot}")
    return dict(middlePoses=len(rows), footProbes=len(rows)*50, armGapMm=round(min(gap.values())*1000))


EDGE_TAGS = {"south", "east", "table", "door", "plant", "sill", "post"}
EDGE_VIEWS = {"middle_edge"+tag for tag in (EDGE_TAGS | {"postside", "southside", "plantside", "doorside"})}
KITCHEN_DETAIL = ("overtray", "trayback", "handpan", "panside", "before", "swing", "face", "cross", "pass", "inside")
NORTH_VIEWS = {"west_"+x for x in ("bedscreen", "palm", "lattices", "corner")}
CROSS_SECTIONS = {"loft_floor": "west middle bed landing hatch", "loft_three": "west middle bed landing hatch",
                  "loft_locmiddle": "middle bed", "loft_locwest": "west middle", "loft_locbed": "bed hatch",
                  "hall_floor": "sickbed store annex lower kitchen turn stair entry pole",
                  "hall_under": "sickbed store stair pole", "hall_kitchenturn": "kitchen turn",
                  "hall_outrooms": "lower annex"}
SECTION_ROOMS = {"inn": ("hall_floor",), "hall": ("hall_floor","hall_under","hall_kitchenturn","hall_outrooms","loft_floor"),
                 "bed": ("loft_locbed","loft_three","hall_under"), "store": ("hall_under","loft_locbed"),
                 "loft": ("loft_floor","loft_three","loft_locwest","loft_locmiddle","loft_locbed","hall_floor"),
                 "west": ("loft_locwest","loft_three"), "middle": ("loft_locmiddle","loft_three"),
                 "sickbed": ("hall_under",), "kitchen": ("hall_kitchenturn",),
                 "lower": ("hall_outrooms","hall_floor"), "annex": ("hall_outrooms","hall_floor")}


def check_sections(study, record):
    require((record["site"],record["project"],record["layout"]) ==
            (study.instance,study.project,study.layout), "全楼剖面版本不符")
    views = record["views"]
    stills = {Path(f.path).stem:f.sha256 for f in study.details.values()}
    after = study.instance == "yuhang_after"
    wanted = SECTION_ROOMS[study.space.split(".")[-1]]
    require(set(views) == set(CROSS_SECTIONS) and len({v["image"] for v in views.values()}) == len(views)
            and all(stills.get(k) == views[k]["image"] for k in wanted), "缺少同一栋客栈的上下层或局部剖面")
    known = {}
    for label, targets in CROSS_SECTIONS.items():
        row = views[label]
        plane = row["plane"]
        upper = label.startswith("loft_")
        require(row["camera"] == ("after_" if after else "") + label
                and abs(plane - (5.239 if upper else 1.632)) < .005
                and 15 < row["span"] < 39 and set(row["positions"]) == set(targets.split()),
                "剖切方向、标高或入口清单不符")
        for key, (u,v,depth) in row["positions"].items():
            require(.003 < u < .997 and .003 < v < .997 and depth > row["eye"][2]-plane,
                    "剖面入口或锚点出框")
            pt = tuple(a+b*c for a,b,c in zip(row["eye"], (u-.5, v-.5, -1),
                                              (row["span"], row["span"]*9/16, depth)))
            require(math.dist(known.setdefault(key, pt), pt) < .002, "剖面放大前后入口不在同一坐标")
            if key in record["anchors"]:
                require(math.dist(pt[:2], record["anchors"][key][1:3]) < .004, "正交剖面不对应工程锚点")
    require(set(record["anchors"]) == ({"landing","entry","stair"} if after else set(known))
            and known["landing"][0] < known["west"][0] < known["middle"][0] < known["bed"][0]
            and known["lower"][0] < known["annex"][0] < known["sickbed"][0] < known["store"][0]
            and math.dist(known["hatch"][:2], known["pole"][:2]) < .45
            and views["hall_floor"]["eye"] == views["loft_floor"]["eye"]
            and views["hall_floor"]["span"] == views["loft_floor"]["span"], "上下层坐标、门序或暗板与单杆不对齐")
    return dict(floorSections=len(wanted), sectionAnchors=len(known))


def check_middle_edge(study, record, door):
    require((record["site"],record["project"],record["layout"]) == (study.instance,study.project,study.layout)
            and record["source"] == study.measurements.middlePass.sha256 and not record["contacts"],
            "中客房家具复测与出入路线错版或发生碰撞")
    rows = record["tests"]
    base = len(door["measurements"])
    require(len(rows) == len(record["feet"]) == base+245 and rows[:base] == door["measurements"]
            and record["feet"][:base] == door["feet"], "内圈绕行或过门测量不全")
    checkpoints = {0: (.355,.626),25: (.355,.563),95: (3.475,.563),165:(3.475,3.643),196:(2.458,3.689),244:(2.458,3.689)}
    for i, (step, feet) in enumerate(zip(rows[base:], record["feet"][base:], strict=True)):
        label, n, vertices, hits, x, y, z, yaw, stride = step
        require(n == i and vertices == 1304 and hits == 0 and label in {"内侧转身","经双椅"}
                and math.dist((x,y), checkpoints.get(i,(x,y))) < .001 and
                (not i or math.dist((x,y),rows[base+i-1][4:6]) < .065) and len(feet) == 2
                and all(3.55 <= floor < level <= 3.65 and .0024 <= level-floor <= .091
                        and 1 <= probes <= count == 25 for floor,level,probes,count in feet)
                and abs(z+.018-min(foot[1] for foot in feet)) < .00001, "中客房内圈绕椅不连续、脚底悬空或相交")
    near = record["nearest"]
    stills = {Path(f.path).stem for f in study.details.values()}
    require(set(near) == set(record["extents"]) == EDGE_TAGS
            and set(record["views"]) == EDGE_VIEWS <= stills, "两椅、门槛或帐床最近距离参考有遗漏")
    for tag, obs in near.items():
        box = record["extents"][tag]
        require(0 <= obs["row"] < len(rows) and obs["part"] and obs["object"] and
                0 <= obs["vertex"] < rows[obs["row"]][2] and
                all(lo-.001 <= v <= hi+.001 for (lo,hi),v in zip(box,obs["actual"],strict=True))
                and abs(math.dist(obs["body"], obs["actual"])-obs["distance"]) < .0001
                and (.001 < obs["distance"] < .008 if tag == "sill" else obs["distance"] > .06),
                "最近点超出家具、支撑或衣袖间距异常")
    for key, frame in record["views"].items():
        tag = key.removeprefix("middle_edge").removesuffix("side")
        require(frame["object"] == tag and frame["row"] == near[tag]["row"] and len(frame["pairs"]) == 2
                and all(.01 < a < .99 and .01 < b < .99 and z > frame["clip"] for a,b,z in frame["pairs"]),
                "中客房近距观察机位未对准对应物件")
    return dict(edgePoses=len(rows), furnitureGapMm=round(1000*min(x["distance"] for k,x in near.items() if k != "sill")))


def check_kitchen_detail(study, record, carry):
    require((record["site"], record["project"], record["layout"]) == (study.instance,study.project,study.layout)
            and record["source"] == study.measurements.carrying.sha256, "厨房托盘复测与走位版本不符")
    rows = record["results"]
    counts = {"圆木盘":180,"白瓷小碗":156,"袍袖":80,"手":80}
    require(len(rows) == len(carry["tests"]) and set(record["nearest"]) == set(counts), "厨房缺少托盘、袖口或指尖测量")
    for row in rows:
        require(set(row) == set(counts), "厨房排演漏测部件")
        for part, (j, gap, obj, point, target, n) in row.items():
            require(obj and n == counts[part] and 0 <= j < 1640 and gap > (.12 if part == "圆木盘" else .04)
                    and abs(math.dist(point,target)-gap)<.0001, "端盘时净距、采样数或接近点异常")
    for key, idx in record["nearest"].items():
        require(0 <= idx < len(rows) and rows[idx][key][1] == min(v[key][1] for v in rows), "未复测最近处")
    hand, pan = record["hand"]
    end = carry["reach"][-1]
    require(math.dist(hand, end["point"]) < .0001 and abs(hand[2]-pan[2]-end["distance"]) < .0001
            and math.dist(hand[:2],pan[:2]) < .0001, "灶前手指未对准锅沿")
    views = record["views"]
    stills = {Path(f.path).stem for f in study.details.values()}
    require(set(views) == {"kitchen_"+v for v in KITCHEN_DETAIL} <= stills, "缺少持盘折身和探手近景")
    ids = [record["nearest"]["圆木盘"]]*2+[len(rows)]*2+[196,218,223,233,241,249]
    for name, i in zip(KITCHEN_DETAIL,ids,strict=True):
        v = views["kitchen_"+name]
        require(v["index"] == i and len(v["rays"]) == len(v["frames"]) == 2, "厨房近景帧序错误")
        for index, (((a,b,z), blocker), hit) in enumerate(zip(v["frames"],v["rays"],strict=True)):
            target = end["under"] if index == 1 and i == len(rows) else ""
            require(.01 < a < .99 and .01 < b < .99 and z > 0 and not blocker and hit["target"] == target
                    and ((not hit["object"] and hit["offset"] is None) or
                         (hit["object"] == target and target and 0 <= hit["offset"] < .07)),
                    "近景被别的器物挡住或碰点超出锅沿")
    return dict(kitchenCloseups=len(views), trayGapMm=round(1000*min(r["圆木盘"][1] for r in rows)),
                sleeveGapMm=round(1000*min(r["袍袖"][1] for r in rows)))


def check_north_wall(study, record):
    """A tall cabinet divides two window groups. The entrance screens are on the opposite wall."""
    require((record["site"], record["project"], record["layout"]) ==
            (study.instance, study.project, study.layout), "西间北墙材料版本不符")
    anchors = record["anchors"]
    ordered = ("西北抽屉柜", "柜上花盆", "地上棕竹", "窗格", "床头双开立柜", "临桌透窗", "近床开启右扇", "帐床")
    require(set(anchors) == set(ordered) and len({part[0] for part in anchors.values()}) == len(ordered)
            and all(anchors[a][1] < anchors[b][1] for a, b in zip(ordered, ordered[1:]))
            and all(4.9 < y < 6.1 and 3.59 < z < 5.5 for _, x, y, z in anchors.values())
            and abs(anchors["地上棕竹"][3] - 3.6) < .01 and anchors["柜上花盆"][3] > 4.4
            and all(anchors[k][2] > 5.9 and anchors[k][3] > 5.2 for k in ("窗格", "临桌透窗", "近床开启右扇")),
            "北墙双窗、两盆植株、立柜或床序变化")
    spans = record["spans"]
    frame, posts = spans["frame"], spans["posts"]
    bounds = spans["bounds"]
    require(len(frame) == 3 and len(posts) == 4 and len(spans["top"]) == 1 and
            set(bounds) == set(anchors) and all(bounds[key]["name"] == v[0] for key,v in anchors.items()),
            "北墙缺少原始窗梃、窗间柱或柜体尺寸")
    left, right = frame[0]["lo"][0], frame[2]["hi"][0]
    near = bounds["床头双开立柜"]
    require(frame[2] == bounds["窗格"] and .82 <= right-left <= 1.04
            and .12 < left-spans["top"][0]["hi"][0] < .65
            and near["lo"][0]-right > .12 and near["hi"][0] < posts[2]["lo"][0]
            and abs(anchors["地上棕竹"][1] - (left+right)/2) < .04
            and left < bounds["地上棕竹"]["lo"][0] < bounds["地上棕竹"]["hi"][0] < right
            and abs(anchors["柜上花盆"][3]-spans["top"][0]["hi"][2]) < .005
            and all(a["hi"][0] < b["lo"][0] for a,b in zip(posts,posts[1:])),
            "柜子遮住西窗、花盆移位或两窗没有独立间隔")
    coverage = {"west_lattices": ordered[:-1], "west_palm": ordered[:3],
                "west_bedscreen": ordered, "west_corner": ordered}
    stills = {Path(f.path).stem: f.sha256 for f in study.details.values()}
    views = record["cameras"]
    require(set(views) == set(coverage) and len({tuple(v["eye"]) for v in views.values()}) == 4
            and len({v["image"] for v in views.values()}) == 4, "西间须有四个独立北墙观察机位")
    for key, targets in coverage.items():
        view = views[key]
        require(stills.get(key) == view["image"] and set(view["positions"]) == set(anchors)
                and all(.01 < u < .99 and .01 < v < .99 and z > 0
                        for u, v, z in (view["positions"][name] for name in targets)),
                f"陈设观察图变化或重点物件出框 {key}")
    return dict(wallViews=len(views), wallAnchors=len(anchors))


def check_actor_sight(view, label):
    require(len(view["targets"]) == 2 and all(not a["occluder"] and len(a["frame"]) == 3
            and a["frame"][2] > 0 and all(.01 <= t <= .99 for t in a["frame"][:2]) for a in view["targets"]),
            f"替身或动作目标被遮挡或出框 {label}")


def check_carrying(study, record, rehearsal):
    """Check loaded movement against every station of the same unladen route."""
    require((record["site"], record["space"], record["project"], record["layout"], record["source"]) ==
            (study.instance, study.space, study.project, study.layout, study.measurements.rehearsal.sha256),
            "持物复测与等身路线不符")
    tests = record["tests"]
    trace = rehearsal["trace"]
    require(record["count"] == len(tests) == len(trace) == rehearsal["poses"]
            and len(tests) >= 300 and not record["contacts"] and .44 <= record["tray"] <= .46
            and all(i == j and vertices >= 1600 and hits == 0
                    for j, (i, vertices, hits) in enumerate(tests)), "托盘下有漏测、穿插或尺寸异常")
    reach = record["reach"]
    require(len(reach) >= 19 and reach[0]["bend"] == 0 and .71 < reach[-1]["bend"] < .76
            and all(not p["clashes"] for p in reach)
            and all(0 < b["bend"]-a["bend"] <= .045 for a, b in zip(reach, reach[1:]))
            and reach[-1]["under"].split(".")[0] == "铸铁锅" and .04 <= reach[-1]["distance"] <= .18
            and math.dist(reach[-1]["point"], (-10.6, -2.1, .963)) < .06, "灶前探手未抵达锅上方或碰到锅沿")
    stills = {Path(f.path).stem for f in study.details.values()}
    views = record["views"]
    require(set(views) == set(KITCHEN_POSES) and {"kitchen_" + key for key in views} <= stills,
            "缺少大堂到灶前的连续排演视角")
    positions = [(-5.6, -8.55), (-7.46, -8.55), (-10.5, -8.55), (-10.5, -7.57), (-10.5, -3.067)]
    previous = -1
    for i, key in enumerate(KITCHEN_POSES):
        view = views[key]
        index = view["index"]
        require(isinstance(index, int) and previous < index <= len(tests)
                and (index == len(tests) if key == "reach" else
                     index < len(trace) and math.dist(trace[index][2:4], positions[i]) < .09)
                and len(view["targets"]) == 2 and all(
                    not a["occluder"] and len(a["frame"]) == 3 and a["frame"][2] > 0
                    and all(.01 <= t <= .99 for t in a["frame"][:2]) for a in view["targets"]),
                f"端盘或探手机位错序、遮挡或出框 {key}")
        previous = index
    return dict(carryPoses=len(tests), reachPoses=len(reach), trayMm=round(record["tray"]*1000),
                handGapMm=round(reach[-1]["distance"]*1000))


def check_jar_groups(fixtures, room):
    """Check the close triangle at the entrance, apart from the two rows of four behind it."""
    jars = fixtures["jars"]
    require(len(jars) == len({q[0] for q in jars}) == 11
            and all(n.split('.')[0] == "卧 · 陶酒坛" and 2.2 < x < 3.55 and -.1 < y < 4.4
                    and .14 < r < .25 for n, x, y, r in jars), "柴房酒坛数量、体积或位置异常")
    for i,a in enumerate(jars):
        for b in jars[:i]:
            require(math.dist(a[1:3],b[1:3]) >= a[3]+b[3]-.001, "酒坛互相穿插")
    front = sorted((row for row in jars if row[2] < 1.42), key=lambda row: row[1])
    rear = [q for q in jars if q[2] > 2.5]
    require(len(front) == 3 and len(rear) == 8
            and all(len({q[0] for q in rear if abs(q[1]-axis) < .1}) == 4 for axis in (2.529, 3.068)),
            "门旁三坛与后方两列四坛的分组不符")
    south, north = sorted(front[:2], key=lambda row: row[2])
    east = front[2]
    dx, dy = east[1]-south[1], north[2]-south[2]
    require(.42 < dx < .55 and .42 < dy < .55 and abs(north[1]-south[1]) < .08
            and abs(east[2]-south[2]) < .12, "门侧三坛的朝向或中心距与核定布置不一致")
    covered = {tuple(pos) for pos, dist, name in room["contacts"]
               if name.split(".")[0] in {"卧 · 陶酒坛","卧 · 红封","卧 · 坛颈草绳","卧 · 坛盖"} and 0 <= dist <= .18}
    require({(61,29),(62,30),(63,31)} <= covered, "酒坛未覆盖实机门侧阻挡点")
    return dict(doorJars=len(front), backJars=len(rear), westGapMm=round(dy*1000), southGapMm=round(dx*1000))


def check_branch(study, record):
    """The visible corner must have real, connected ground in both directions."""
    from types import SimpleNamespace
    branch = SimpleNamespace(space="yuhang.branch", instance=study.instance, project=study.project, layout=study.layout)
    outcome = check_dressed_routes(branch, record)
    groups = {}
    for label, _, x,y,*_ in record["trace"]:
        groups.setdefault(label, []).append((x,y))
    endpoints = [
        ((-2.547,-36.465),(-6.671,-61.329)), ((-6.671,-61.329),(-2.547,-36.465)),
        ((-2.544,-39.631),(-15.113,-39.631)), ((-15.113,-39.631),(5.226,-40.371)),
    ]
    stills = {Path(f.path).stem for f in study.details.values()}
    require(outcome["rehearsalRoutes"] == outcome["fullTurns"] == 4
            and {"inn_"+n for n in ("depth","backlane","westlane","eastlane","doorin")} <= stills,
            "巷内缺少接续的四条路线、反打或进门取景")
    for seq, (start,end) in zip(groups.values(),endpoints,strict=True):
        require(math.dist(seq[0], start) < .02 and math.dist(seq[-1],end) < .02
                and min(math.dist((-2.544,-39.631), point) for point in seq) < .71, "横街接点或方向不符")
    return dict(branchPoses=outcome["poses"])


def check_gallery_spacing(record):
    tests = record["tests"]
    spacing = record["spacing"]
    require(set(tests) == set(spacing) == {"west","middle","bed","loft","stairs"},
            "托盘复测缺少客房、北廊或梯段")
    closest = []
    for tag, group in spacing.items():
        require(len(group) == len(tests[tag]) and group, "托盘距离缺少姿态")
        for (i, n, hits), (j, delta, obj, vertex, point, on, sample_count) in zip(tests[tag],group,strict=True):
            require(i == j and not hits and n >= 1640 and obj and sample_count == 336
                    and 0 <= vertex < n and len(point) == len(on) == 3
                    and .08 <= delta < 5 and abs(math.dist(point,on)-delta)<.0001,
                    "木盘、碗与门框、柱头或临近陈设余量不足")
            closest.append(delta)
    return dict(trayGapMm=round(min(closest)*1000), trayVertices=336*len(closest))


def check_dressed_routes(study, record):
    """Reject a centreline-only test or a sparse pose list with an untested threshold."""
    require(record["site"] == study.instance and record["space"] == study.space
            and record["project"] == study.project and record["layout"] == study.layout
            and record["standing"] == 1.77 and record["shoulder"] == .55
            and not record["ground"] and not record["intersections"],
            "替身尺寸、支撑面、衣袖或脚部碰撞未通过复测")
    trace, soles = record["trace"], record["boots"]
    card = study.space.rsplit(".", 1)[-1]
    floor = 3.6 if card in {"loft", "west", "middle", "bed"} else 0.
    require(len(trace) == record["poses"] == len(soles) and record["samples"] >= 1300 * len(trace),
            "等身采样数量或鞋底记录不符")
    paths = {}
    for row, boot in zip(trace, soles, strict=True):
        label, phase, x, y, z, yaw, stride = row
        right, left, dz_right, dz_left, seams = boot
        require(phase in {"走位", "转角", "回身"} and label
                and all(math.isfinite(a) for a in (x, y, z, yaw, stride, dz_right, dz_left))
                and min(right, left) >= 12 and 0 <= seams <= left + right
                and max(abs(dz_left), abs(dz_right)) <= .083
                and abs(dz_left - dz_right) <= .078
                and abs(z-floor-(dz_left+dz_right)/2) < .00001, "脚底取样、落点或门槛高度不符")
        path = paths.setdefault(label, [])
        if path:
            prev = path[-1]
            require(math.dist((x, y), prev[2:4]) <= .07201
                    and abs(math.remainder(yaw-prev[5], math.tau)) <= math.pi/12+.00001,
                    "穿衣替身跳过了一段通路或转角")
        path.append(row)
    if study.space in INN_EXTENSION:
        inward = paths["跨门绕桌至床前"]
        outward = paths["床前沿桌回门外"]
        locker = paths["到柜前取物"]
        axis = -13.239 if card == "lower" else -4.15
        require(abs(inward[0][2] - axis) < .005 and inward[0][3] < -1.4
                and inward[-1][3] > 3 and locker[-1][3] > 4.
                and math.dist(inward[0][2:4], outward[-1][2:4]) < .002
                and math.dist(inward[-1][2:4], outward[0][2:4]) < .002
                and any(abs(q[3]+1.) < .04 and abs(q[2]-axis) <= .04 for q in inward)
                and any(abs(q[3]+1.) < .04 and abs(q[2]-axis) <= .04 for q in outward),
                "补景门槛、床前或柜前取物动线未核实")
    minimum = {"bed":5, "store":3, "inn":5, "hall":5, "loft":3, "kitchen":2, "lower":4, "annex":4}
    require(len(paths) >= minimum.get(card, 1), "等身复测路线不足")
    turns = 0
    for path in paths.values():
        require(math.dist(path[0][2:4], path[-1][2:4]) > .7 and any(abs(q[-1]) > .5 for q in path),
                "缺少跨步位移")
        rotation = [q for q in path if q[1] == "回身"]
        if not rotation and card == "loft":
            continue
        require(len(rotation) == 24 and all(math.dist(q[2:4], rotation[0][2:4]) < .001
                and abs(q[5]-rotation[0][5]-i*math.pi/12) < .00001 for i,q in enumerate(rotation)),
                "未在走位终点完整回身")
        turns += 1
    require(turns >= len(paths) - int(card == "loft"), "缺少回身姿态")
    return dict(poses=len(trace), rehearsalRoutes=len(paths), fullTurns=turns)


ROOM_LIGHT_BOUNDS = {
    # Three distinct faces meet at the top of the stairs. The outside roof test
    # by itself cannot detect a fill lamp leaking through a neighbouring wall.
    "灶台窗光": ((-12.52, -7.6, 0), (-6, -1, 3.5)),
    "厨下软光": ((-12.52, -7.6, 0), (-6, -1, 3.5)),
    "廊下暖光": ((-14, -9.56, 0), (-6, -7.6, 3.5)),
    "卧 · 西墙回光": ((5, -.5, 3.6), (12.5, 6, 7)),
    "卧 · 书案回光": ((5, -.5, 3.6), (12.5, 6, 7)),
    "卧 · 床尾天光": ((5, -.5, 3.6), (12.5, 6, 7)),
    "卧 · 门头回光": ((5, -.5, 3.6), (12.5, 6, 7)),
    "卧 · 门口旧纸回光": ((7.08, -1, 0), (12.5, 6, 3.5)),
    "卧 · 柴房地反射": ((7.08, -1, 0), (12.5, 6, 3.5)),
    "柴门落光": ((-6, -12.5, 0), (12.5, -2, 3.5)),
    "侧边采光": ((-6, -12.5, 3.6), (12.5, -2, 7)),
    "东座窗光": ((-6, -12.5, 0), (12.5, -2, 7)),
}


def check_inn_envelope(study, record):
    """Cross-check the saved orthographic views and the closest sampled point on each interior light."""
    require(record["site"] == study.instance and record["project"] == study.project
            and record["layout"] == study.layout, "屋面复测对应其他工程或布局")
    after = study.instance == "yuhang_after"
    expected = {"hall", "loft"} if after else {key.split(".")[1] for key in INN_MAPS} | {"lower", "annex"}
    frames = record["frames"]
    require(expected == set(frames), "整楼俯视切面不全")
    for card, frame in frames.items():
        span, _ = inn_plan_frame(card)
        camera = ("after_" if after else "") + card + "_plan"
        require(frame["camera"] == camera and frame["projection"] == "ORTHO"
                and math.isfinite(frame["z"]) and frame["z"] > 0
                and math.dist(frame["axis"], [0, 0, -1]) < .0001
                and abs(frame["span"] - span) < .0001
                and abs(frame["layoutSpan"] - span) < .0001
                and abs(frame["clip"] - inn_plan_clip(card, frame["z"])) < .0001,
                f"俯视机位、切面或布局文件与工程不一致 {card}")
    lights = record["lights"]
    names = {row["name"] for row in lights}
    require(len(names) == len(lights) == record["tested"]
            and {"廊外日光", "转角天光", "楣间返光", *ROOM_LIGHT_BOUNDS} <= {s.split(".")[0] for s in names},
            "缺少屋檐下的灯面复测或有重名灯具")
    for row in lights:
        x, y, z = row["extreme"]
        bounds = ROOM_LIGHT_BOUNDS.get(row["name"].split(".")[0])
        if bounds:
            low, high = row["box"]
            require(len(low) == len(high) == 3 and all(
                lo < a <= p + .0001 and p - .0001 <= b < hi and a <= b
                for lo, a, p, b, hi in zip(bounds[0], low, (x, y, z), high, bounds[1])),
                f"灯面超出房间或与实测采样不符 {row['name']}")
        # Same roof profile as the main set, evaluated in world metres.
        a, b = (x+14.794)/28.088, abs(y+3.25)/10.16
        top = 7.183 + 2.751*(1-b)**1.625 + (2*a-1)**20*.57*b*b if b <= 1 else 0
        require(row["probes"] == 321 and 0 < row["examined"] <= row["probes"]
                and .0 <= a <= 1. and .0 <= b <= 1. and math.isfinite(z)
                and len(row["dim"]) == 2 and all(math.isfinite(q) and q > 0 for q in row["dim"])
                and row["gap"] > 0 and abs(top-z-row["gap"]) < .00001,
                f"灯面穿过屋瓦或取样无效 {row['name']}")
    return dict(areaLights=len(names), roofClearanceMm=round(min(t["gap"] for t in lights)*1000),
                planCameras=len(frames))


def check_visibility(study, record):
    """Recompute occlusion flags from measured rays, including close-up subject identity."""
    require(record["site"] == study.instance and record["project"] == study.project
            and record["layout"] == study.layout, "机位复测对应其他工程")
    prefix = study.space.rsplit(".", 1)[-1] + "_"
    views = {name: row for name, row in record["frusta"].items() if name.startswith(prefix)}
    must = {prefix + pose for pose in ("front", "reverse", "side", "wide")}
    after = study.instance == "yuhang_after"
    if after:
        require(study.space in {"yuhang.hall", "yuhang.loft"}
                and all(Path(item.path).parent.name == "house_yuhang_after" for item in study.details.values())
                and all(Path(item.path).parent.name == ("plans_yuhang_after" if title == "俯视布局" else
                        "house_yuhang_after") for title, item in study.comparisons.items()),
                "变景对照图混用常态机位")
    for title, file in study.details.items():
        if study.space == "yuhang.bed" and (title in INSERT_TITLES or title in INN_HATCH_VIEWS):
            continue  # verified separately against the as-shot setup, footage and image receipts
        path = Path(file.path)
        name = path.stem.removesuffix("_open").removesuffix("_ajar")
        # Diagnostic cameras are verified separately, with the actual cut height or point of contact.
        if path.stem in SECTION_ROOMS.get(study.space.split(".")[-1], ()):
            continue
        if study.space == "yuhang.west" and path.stem in NORTH_VIEWS:
            continue
        if study.space == "yuhang.middle" and (path.stem in EDGE_VIEWS or path.stem == "loft_blockmiddle"
                or path.stem in {"middle_pose"+t for t in ("threshold","chair","turn","bedside","out","junction")}):
            continue
        if study.space == "yuhang.kitchen" and path.stem in {"kitchen_"+s for s in KITCHEN_DETAIL}:
            continue
        if study.space in SHAFT_ROOMS and name in HATCH_VIEWS:
            continue  # orthographic and approach views measured by check_hatch_views
        if study.space in {"yuhang.loft", "yuhang.west"} and name in {"loft_block" + pose for pose in GALLERY_POSES}:
            continue
        if study.space == "yuhang.hall" and name in {"hall_register_" + pose for pose in COUNTER_POSES}:
            continue
        if study.space == "yuhang.kitchen" and name in {"kitchen_" + pose for pose in KITCHEN_POSES}:
            continue
        if study.space == "yuhang.sickbed" and name in {"sickbed_" + pose for pose in
                                                        BED_REST | {"blockdoor", "blockturn", "blockreach"}}:
            continue  # checked against the posed body, separately
        stem = {"yuhang": "bed_", "yuhang_store": "store_"}.get(path.parent.name, "")
        must.add(stem + name)
    require(must <= record["frusta"].keys(), "取景方向或细节机位缺项")
    views.update({name: record["frusta"][name] for name in must})
    for name, row in views.items():
        distance, obj = row["axis"]
        close = name == "bed_latch" and obj == "卧 · 床脚内藏木舌" and .46 < distance < .57
        require(row["camera"] == ("after_" if after else "") + name and not row["needsReview"]
                and row["nearSubject"] == close and math.isfinite(distance) and distance > 0
                and (name not in {"hall_ledgerfoot","hall_corner","loft_fromdoor"} or distance > 3.5)
                and row["rays"] == 493 and row["center"] == 77
                and 0 <= row["near"] <= row["rays"] and 0 <= row["blocked"] <= row["center"]
                and (close or (row["near"]/row["rays"] <= .22 and row["blocked"]/row["center"] <= .14
                               and distance >= .65)), f"取景机位被遮挡或测量不符 {name}")
    return dict(frusta=len(views), sightlines=sum(r["rays"] for r in views.values()))


def check_resting(study, record):
    """Verify the bolster, head and neck support, heels and four sight lines."""
    require(record["site"] == study.instance and record["space"] == study.space
            and record["project"] == study.project and record["layout"] == study.layout
            and not record["temporaryDuvetContacts"], "卧姿与工程不符或覆被穿插")
    poses = record["steps"]
    require(len(poses) == 5 and {s["offset"] for s in poses} == {0., -.047, -.025, .025, .047},
            "缺少床面中央及两侧卧姿")
    for step in poses:
        require(step["support"] == "长枕浅驼布套" and not step["contacts"]
                and step["compressionSamples"] > 0 and 0 <= step["occiputGap"] < .006
                and step["neckSamples"] >= 12 and 10 < step["pitch"] < 35
                and len(step["heelGap"]) == 2 and all(0 <= h < .016 for h in step["heelGap"])
                and 1.5 < step["span"] < 2.1 and step["surface"] < step["pillowTop"] < step["center"],
                "枕面支撑、卧姿净距或双脚落点异常")
    views = record["cameras"]
    require(set(views) == BED_REST
            and {Path(file.path).stem for file in study.details.values()} >= {"sickbed_" + n for n in BED_REST}
            and all(c["hit"] == "排演 · 卧榻" and len(c["nose"]) == 3 and c["nose"][2] > 0
                    and all(.075 < v < .925 for v in c["nose"][:2]) for c in views.values()),
            "卧姿远近机位缺图、面部出框或被遮挡")
    return dict(recumbentPoses=len(poses), restViews=len(views))


def check_blocking(study, record, room, points):
    """Require a room-specific, mesh-bound rehearsal in addition to centre-line clearance."""
    require(record["site"] == study.instance and record["space"] == room["space"] == study.space
            and record["layout"] == study.layout and record["project"] == study.project
            and not record["ground"] and not record["intersections"], "等身排演有穿插、悬空或版本不符")
    poses = record["trace"]
    require(record["poses"] == len(poses) and record["samples"] >= 100*len(poses)
            and 1.65 <= record["standing"] <= 2.1 and record["shoulder"] >= .45,
            "排演几何采样或人物尺度不完整")
    phases = {}
    for step in poses:
        require(len(step) == 7 and all(math.isfinite(v) for v in step[1:]), "姿态参数错误")
        phases.setdefault(step[0], []).append(step[1:])
    require({k: len(v) for k, v in phases.items()} == record["by"]
            and {"过门", "绕椅", "弯身探手", "椅后回身", "床边回身", "门内回身"} <= phases.keys(),
            "缺少进门、绕椅或床边等身排演")
    positions = {tuple(key): p for key, p in room["points"]}
    require(set(positions) == points and len(positions) == len(room["points"])
            and all(len(p) == 3 and all(math.isfinite(t) for t in p) for p in positions.values())
            and room["samples"] >= len(points)+room["neighbours"] and room["min_radius"] >= .18
            and room["buffer"] >= .025 and room["min_distance"][0] >= room["min_radius"]+room["buffer"]-1e-5,
            "缺少房间落点映射或绕行余量不足")
    # The two doorway cells are part of the projected game survey.
    threshold = [positions.get((x, 10)) for x in (86, 87)]
    require(all(threshold), "缺少病房门槛落点")
    left, right = threshold
    require(left[0] < right[0] and abs(left[1]-right[1]) < .02
            and phases["过门"][0][1] < left[1] < phases["过门"][-1][1]
            and all(left[0] <= p[0] <= right[0] for p in phases["过门"])
            and any(p[4] >= .95 for p in phases["弯身探手"])
            and {"门槛等身排演", "绕椅等身排演", "床边等身排演"} <= study.details.keys(),
            "门槛走位、探手或排演图缺失")
    for action in ("门内回身", "椅后回身", "床边回身"):
        sectors = {round(12*step[3]/math.pi) % 24 for step in phases[action]}
        require(len(sectors) == 24, f"{action}未覆盖整圈")
    return dict(poses=len(poses), samples=record["samples"], rehearsals=len(phases))


def crosses_opening(trace, door):
    """Intersect the route with the central plane of the measured clear opening."""
    axis = ("X", "Y").index(door["axis"])
    side = 1-axis
    centre = door["origin"]
    for p, q in zip(trace, trace[1:]):
        if p[axis] == q[axis]:
            continue
        t = (centre[axis] - p[axis]) / (q[axis] - p[axis])
        if 0 <= t <= 1:
            level = p[2] + t*(q[2]-p[2])
            offset = p[side] + t*(q[side]-p[side]) - centre[side]
            if abs(level-centre[2]) <= .075 and abs(offset)+.264 <= door["width"]/2:
                return True
    return False


def check_traversal(study, record):
    """Verify the surveyed inn doorways against actual routes on this mesh."""
    require(record["site"] == study.instance and record["project"] == study.project
            and record["layout"] == study.layout and not record["incomplete"] and not record["contacts"],
            "穿行记录缺项、存在碰撞或对应其他实例")
    paths = record["measurements"]
    doors = record["portals"]
    required = {frozenset((name, target)) for target, rooms in
                (("loft", ("bed", "middle", "west")), ("hall", ("sickbed", "store", "kitchen", "inn")))
                for name in rooms}
    if study.space in INN_EXTENSION:
        join = (study.space.split(".")[-1], INN_EXTENSION[study.space].split(".")[-1])
        required.add(frozenset(join))
        require(any((d["start"], d["end"]) == join and
                    crosses_opening(paths["房间入口_" + join[0]]["trace"], d) for d in doors),
                "楼下补景和相邻空间的通行记录不符")
    pairs = {frozenset((d["start"], d["end"])) for d in doors}
    require(required <= pairs and len(doors) == len(pairs), "缺少客栈主要门洞或门洞重复")
    floors = {}
    for d in doors:
        require(d["start"] != d["end"] and d["axis"] in ("X", "Y")
                and d["height"] >= 1.96 and d["width"] >= .66 and abs(d["sill"]) <= .075
                and d["over"] and d["under"] and len(d["jambs"]) == 2 and all(d["jambs"])
                and any(crosses_opening(p["trace"], d) for p in paths.values()),
                "门洞净宽、净高、门槛或相应穿行路线不符")
        for room in (d["start"], d["end"]):
            z = d["origin"][2]
            require(abs(floors.setdefault(room, z)-z) <= .075, "同一房间门洞楼层不一致")
    require(floors["loft"] > floors["hall"], "回廊和大堂楼层不符")
    seen, samples, flights = set(), 0, 0
    for name, route in paths.items():
        trace = tuple(tuple(p) for p in route["trace"])
        lengths = [math.dist(a, b) for a, b in zip(trace, trace[1:])]
        steps = route["steps"]
        count = len(trace) if steps else 1+sum(max(1, math.ceil(n/.045)) for n in lengths)
        require(len(trace) > 1 and trace not in seen and trace[::-1] not in seen
                and min(lengths) > 0 and abs(sum(lengths)-route["distance"]) <= .00001
                and route["stations"] == count and route["ceiling"][0] >= 1.86
                and route["minFree"][0] >= (.1279 if steps else .1609)
                and not any(route[k] for k in ("gaps", "contacts", "blocked", "examples")),
                f"{name} 路线、采样数或净空不符")
        if steps:
            flights += 1
            require(len(steps) == len(trace) and abs(trace[0][2]-floors["hall"]) <= .075
                    and abs(trace[-1][2]-floors["loft"]) <= .075
                    and all(surface and math.dist(pos, pt) <= .002
                            for (pos, surface), pt in zip(steps, trace))
                    and all(0 <= b[2]-a[2] <= .19 for a, b in zip(trace, trace[1:])),
                    "楼梯踏面、落脚点或上下层连接不符")
        seen.add(trace)
        samples += count
    require(flights, "未核对楼梯踏面")
    return dict(doorways=len(doors), crossings=len(paths), checkpoints=samples)


def check_inn_details(study, scene, room, details):
    """Cross-check the estimates in the report against the evaluated Blender geometry."""
    require(details["project"] == study.project, "陈设检测对应其他工程")
    radius = scene["min_radius"]
    distance = room["minimum" if study.space == "yuhang.store" else "min_distance"][0]
    require(radius >= .18 and distance >= radius+.025-.00001 and not room["narrow"],
            "通行余量不足或仍有狭窄点")
    values = dict(clearanceMm=round(distance*1000))
    if study.space == "yuhang.store":
        planks = details["timber"]
        levels = {round(board[1][2], 3) for board in planks}
        fronts = [min(board[0][1] for board in planks if round(board[1][2], 3) == z) for z in levels]
        fabric = details["fabric"]
        depth = fabric[1][2] - fabric[0][2]
        surfaces = {"卧 · 灰褐矮方物", "卧 · 横编", "卧 · 细织条", "卧 · 草编包角"}
        footprint = {tuple(pos) for pos, dist, name in room["contacts"]
                     if name.split(".")[0] in surfaces and 0 <= dist <= radius}
        require(0 < depth < .03 and details["hem"] >= 1 and details["woven"] >= 2
                and 0 < room["lowThreshold"] < depth
                and {(63, 22), (64, 21), (64, 22)} <= footprint,
                "低矮编织物厚度、包边或实机阻挡落点不符")
        sill = room["thresholdTrace"]
        require(len(sill) >= 3 and all(name and -.035 < h < .05 for _, name, h in sill)
                and all(0 < b[0]-a[0] <= .015 for a, b in zip(sill, sill[1:]))
                and sum(tag == "卧 · 门槛木" for _, tag, _ in sill) >= 8
                and sill[0][1] != "卧 · 门槛木" != sill[-1][1], "门槛前后缺少连续落脚面")
        require(len(levels) == 6 and max(fronts)-min(fronts) <= .01
                and details["matSpace"] > 0 and len(room["steps"]) >= len(levels),
                "柴垛级数、踏面前沿或灰褐方物位置不符")
        values.update(treads=len(levels), matGapMm=round(details["matSpace"]*1000),
                      fabricMm=round(depth*1000))
    else:
        left, right = details["long"], details["short"]
        gap = details["table"][0][1] - details["chair"][1][1]
        passage = right[0][0]-left[1][0]
        require(abs(left[1][1]-right[1][1]) < .002 and left[0][1] < right[0][1]
                and passage > 2*radius and abs(passage-details["freePassage"]) < .002
                and gap > 2*radius and abs(gap-details["chairGap"]) < .002,
                "书架端部、架间通道或案椅间距不符")
        openings = details["openings"]
        offset = details["window"][0][0] - details["bed"][1][0]
        require(0 < offset < 1 and abs(details["footGap"]-offset) < .002,
                "床后必须为实墙，第一组格窗从床尾以东开始")
        require(not details["intersections"] and len(openings) >= 3
                and openings[0][0] == openings[-1][0] == 0 and max(a for a, _ in openings) >= 78
                and all(len(angles) == 4 and all(abs(abs(v)-a) < .01 for v in angles)
                        for a, angles in openings), "四扇窗开合或碰撞检查不完整")
        values.update(deskGapMm=round(gap*1000), aisleMm=round(passage*1000), casements=len(openings),
                      footGapMm=round(offset*1000))
    return values


def spatial_fingerprint(tree, key):
    """Bind room, ancestors, and each endpoint of a connected opening."""
    passages = [p for p in tree.passages if key in (p.start, p.end)]
    nodes = {}
    for node in {key, *(v for p in passages for v in (p.start, p.end))}:
        while node and node not in nodes:
            n = tree.nodes[node]
            nodes[node] = n.model_dump(mode="json")
            node = n.parent
    content = dict(nodes=nodes, passages=[p.model_dump(mode="json") for p in passages])
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def check_spatial_files(owner, assets, tree, key, state):
    """Check the actual linked files too. A pinned but missing LOD or module is stale."""
    room = tree.nodes[key]
    project = tree.nodes[room.site].states[state.instance]
    links = [state.blender, state.layout, project.evidence, *(v for _, v in project.lod)]
    rooms = {key}
    for edge in tree.passages:
        if key in (edge.start, edge.end):
            rooms.update([edge.start, edge.end])
            links.append(edge.evidence)
    for room_id in rooms:
        links.extend(tree.nodes[room_id].modules)
    for link in links:
        if link is None:
            continue
        asset = assets[link.id]
        require(asset.sha256 == link.sha256 and asset.version == link.version and asset.status != "retired",
                "相连空间或分级模型已换版")
        file_at(owner, File(path=asset.path, sha256=link.sha256),
                {".blend", ".glb", ".fbx", ".gltf", ".obj", ".json", ".toml"})


def validate(owner, state, space, evidence, fingerprint, tree):
    require(state.inspection and fingerprint(state) == state.inspection.fingerprint,
            "环境内容已变，须重新复核")
    study = Study.model_validate(data(owner, evidence))
    require(study.spatial == spatial_fingerprint(tree, space), "空间定位、连接或构件已变，须重新复核")
    require((study.space, study.instance, study.project, study.layout) ==
            (space, state.instance, state.blender.sha256, state.layout.sha256)
            and study.viewFiles == {k: v.sha256 for k, v in state.views.items() if v},
            "复核版本与资产库不一致")
    file_at(owner, study.checkpoint, {".rpg"})
    stats = check_measurements(owner, study)
    sessions, rounds = set(), []
    for i, item in enumerate(study.rounds):
        # A single favourable recheck can overlook a mismatch, as happened
        # between the third and fourth bedroom reviews. Bind both to this edit.
        session, info = check_round(owner, study, item, i >= len(study.rounds)-2)
        require(session not in sessions, "重复会话不能充当新一轮挑战")
        sessions.add(session)
        rounds.append(info)
    require(session == state.inspection.reviewer, "末轮报告与验收人不符")
    images = {}
    used = set(study.viewFiles.values())
    for group in (study.comparisons, study.details):
        for title, file in group.items():
            file_at(owner, file, {".jpg", ".png", ".webp"})
            require(file.sha256 not in used and title not in images, "定装图与工程对照不可混用或重名")
            images[title] = dict(**file.model_dump(), fileState="ready")
            used.add(file.sha256)
    stills = {f.title: check_footage(owner, f, study) for f in study.footage}
    require(len(stills) == len(study.footage) and not set(stills).intersection(images), "影片对照名称重复")
    substitutions = {}
    if space in INN_INTERIORS:
        substitutions = data(owner, study.measurements.anchorGeometry)["overrides"].get(space.split(".")[-1], {})
    floor = None
    if space in {"yuhang.hall", "yuhang.loft"}:
        floor = inn_floor_map(study, data(owner, study.measurements.sections), tree)
    return dict(passed=True, reason="", stats=stats, rounds=rounds, files=images, meshCentres=substitutions, floor=floor,
                observations=study.observations, limits=study.limits, stills=stills)


def inspect_catalog(owner, reg, fingerprint):
    workflow = owner / "workflow.json"
    if not workflow.is_file():
        return
    rule = json.loads(workflow.read_bytes()).get("environment_review")
    if rule is None:
        return
    require(rule == RULE, "环境独立复核配置无法识别")
    assets = {a.id: a for a in reg.assets}
    for home in reg.environments.values():
        for state in [home, *home.variants.values()]:
            try:
                require(state.inspection, "待实机复走与独立复核")
                ref = state.inspection.evidence
                asset = assets[ref.id]
                require(asset.subject == state.card and asset.kind == "plan"
                        and asset.sha256 == ref.sha256 and asset.status != "retired"
                        and all(v in asset.sources for v in (state.blender, state.layout, state.master,
                                                              *state.views.values())),
                        "复核资料未绑定本版工程及五视图")
                site = reg.buildings[state.instance].site
                key = reg._space_ids[(site, home.area)]
                check_spatial_files(owner, assets, reg._spatial, key, state)
                state._field_review = validate(owner, state, key, File(path=asset.path, sha256=ref.sha256),
                                               fingerprint, reg._spatial)
            except (OSError, KeyError, ValueError, TypeError, IndexError, yaml.YAMLError) as exc:
                reason = str(exc) if type(exc) is ValueError else "独立复核证据缺失或格式错误"
                state._field_review = dict(passed=False, reason=reason)
                if state.status == "current":
                    raise ValueError(f"{state.card} 无法作为已验收环境使用，{reason}") from exc


if __name__ == "__main__":
    output = Path(__file__).with_name("schemas") / "environment-review.schema.json"
    output.write_text(json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema",
                                  **Study.model_json_schema()}, ensure_ascii=False, indent=2)+"\n", "utf8")
