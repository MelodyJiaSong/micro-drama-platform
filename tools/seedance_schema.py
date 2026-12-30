"""Seedance 视频输入 v1。结构化原稿是唯一来源，提示词由 render 生成。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

VERSION = "seedance-inputs/v1"
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r'^[^\r\n@]+$')]
Detail = Annotated[Text, Field(min_length=8)]
Key = Annotated[str, Field(pattern=r'^[A-Za-z0-9_一-龥-]+$')]
Ms = Annotated[int, Field(ge=0, le=30000)]
SOUND = "声音：仅保留指定对白、自然环境声和动作声，不要背景音乐或配乐。对白优先，有人说话时压低环境声和动作声，逐字清楚。"
KINDS = {"image": "图片", "audio": "音频", "video": "视频"}
PURPOSE = {"plate": "plate", "overhead": "layout", "blocking": "layout",
           "card": "identity", "voice": "voice",
           "firstFrame": "frame", "prop": "prop", "motion": "motion",
           "continuity": "continuity", "style": "style", "ambience": "ambience"}


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Reference(StrictModel):
    asset: Key
    assetVersion: Text
    slot: Literal["plate", "overhead", "blocking", "card", "voice",
                  "firstFrame", "prop", "motion", "continuity", "style", "ambience"]
    character: Text | None
    kind: Literal["image", "audio", "video"]
    tag: Annotated[str, Field(pattern=r"^@(图片|音频|视频)[1-9][0-9]*$")]
    role: Text
    usage: Detail
    purpose: Literal["plate", "layout", "identity", "voice", "frame", "prop",
                     "motion", "continuity", "style", "ambience"]
    referenceUse: Literal["generation-reference"]
    path: Text
    name: Text
    sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    bytes: Annotated[int, Field(gt=0)]
    emotions: list[Text] = Field(default_factory=list)


class Uploads(StrictModel):
    inputs: list[Reference]


class Actor(StrictModel):
    name: Text
    marker: Text
    appearance: Detail
    performance: Detail


class Beat(StrictModel):
    startMs: Ms
    endMs: Ms
    movement: Text
    action: Detail


class Line(StrictModel):
    startMs: Ms
    endMs: Ms
    speaker: Text
    delivery: Text
    words: Text
    voiceOver: bool = False


class Shot(StrictModel):
    key: Key
    positionReference: Annotated[str,Field(pattern=r"^@(图片|视频)[1-9][0-9]*$")] | None = None
    actors: list[Actor]
    scene: Detail
    frameZero: Detail
    positions: Detail
    beats: list[Beat] = Field(min_length=1)
    camera: Detail
    light: Detail
    sound: Detail
    dialogue: list[Line]
    endFrame: Detail


class Prompt(StrictModel):
    id: Key
    mode: Literal["scene", "insert", "textOnly"]
    seconds: Annotated[int, Field(ge=1, le=30)]
    ratio: Literal["16:9", "9:16", "1:1", "3:4", "4:3", "21:9"]
    shots: list[Shot] = Field(min_length=1, max_length=1)
    style: Detail
    negatives: list[Text] = Field(min_length=1)
    requirements: Detail


Hash = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class Staging(StrictModel):
    key: Key
    camera: Text
    view: Text | Annotated[str, Field(pattern=r"^@(图片|视频)[1-9][0-9]*$")]
    positions: Detail
    contacts: dict[Text, Text]
    changes: dict[Text, Detail] = Field(default_factory=dict)


class BoundShot(StrictModel):
    item: Annotated[int, Field(gt=0)]
    text: Annotated[str, Field(min_length=1)]
    staging: Staging
    characterPackages: dict[Text, Key]
    inputViews: dict[Literal["plate","camera","figures"], Hash] = Field(default_factory=dict)
    overhead: dict | None = None
    part: Key


class BoundGroup(StrictModel):
    id: Key
    title: Text
    seconds: Annotated[int, Field(ge=1, le=30)]
    prefix: str
    suffix: str
    promptSpec: Prompt
    promptPath: Text
    promptSha256: Hash
    shots: list[BoundShot] = Field(min_length=1, max_length=1)
    inputs: list[Reference]
    space: dict | None = None
    alternatives: list["BoundGroup"] = Field(default_factory=list)
    textOnly: bool = False


class CompiledPlan(StrictModel):
    schemaVersion: Literal["seedance-inputs/v1"]
    model: Annotated[Text, Field(pattern=r"(?i)^seedance\s*2\.[56]$")]
    format: Annotated[Text, Field(pattern=r"\b(480p|720p|1080p)\b")]
    cutSha256: Hash
    visualUsage: dict[str, dict]
    groups: list[BoundGroup] = Field(min_length=1)


class BoardFrame(StrictModel):
    title: Text
    image: Text
    sha256: Hash
    startFrame: Annotated[int, Field(ge=0)]
    endFrame: Annotated[int, Field(gt=0)]
    referenceUse: Literal["preview-only"]


class BoardItem(StrictModel):
    chapter: Key
    shot: Key
    key: Key
    title: Text
    detail: Text
    image: Text
    subtitle: str
    t: Annotated[int, Field(ge=0)]
    end: Annotated[int, Field(gt=0)]
    frames: list[BoardFrame] = Field(min_length=1)
    referenceUse: Literal["preview-only"]


class BoardChapter(StrictModel):
    id: Key
    title: Text
    t: Annotated[int, Field(ge=0)]


class StoryboardPreview(StrictModel):
    storyboardSchema: Literal["seedance-storyboard/v1"]
    version: Literal[3]
    title: Text
    part: Key
    lang: Text
    tagline: Text
    chapters: list[BoardChapter] = Field(min_length=1)
    video: Annotated[Text, Field(pattern=r"\.mp4$")]
    sha256: Hash
    editVersion: Key
    duration: Annotated[float, Field(gt=0)]
    fps: Annotated[int, Field(gt=0, le=120)]
    referenceUse: Literal["preview-only"]
    items: list[BoardItem] = Field(min_length=1)
    seedance: CompiledPlan


def require_storyboard(data):
    board = StoryboardPreview.model_validate(data)
    plan = board.seedance
    require(board.sha256 == plan.cutSha256, "故事板与输入视频版本不符")
    require(len(board.items) == len(plan.groups), "一个连续镜头须对应一个生成组")
    starts = [(item.chapter, item.t) for i, item in enumerate(board.items)
              if i == 0 or item.chapter != board.items[i-1].chapter]
    require(starts == [(chapter.id, chapter.t) for chapter in board.chapters], "场次与故事板时间不符")
    cursor = 0
    for i, (item, group) in enumerate(zip(board.items, plan.groups), 1):
        require(len(group.shots) == len(group.promptSpec.shots) == 1 and not group.alternatives,
                "连续镜头不可拆分或重复生成")
        shot = group.shots[0]
        body = group.promptSpec.shots[0]
        require(group.id == group.promptSpec.id == board.part + "_" + item.key and
                shot.item == i and shot.part == board.part and
                item.key == item.chapter + "_" + item.shot == shot.staging.key == body.key
                and item.title == group.title, "故事板镜号或标题与输入不符")
        require(item.t * board.fps == cursor and item.end-item.t == group.seconds == group.promptSpec.seconds,
                "故事板与生成时长不符")
        require(item.image == item.frames[0].image and len(body.beats) == len(item.frames), "动作帧与提示词不符")
        for frame, beat in zip(item.frames, body.beats):
            usage = plan.visualUsage.get(frame.image, {})
            require(usage.get("sha256") == frame.sha256 and usage.get("referenceUse") == "preview-only",
                    "故事板帧版本或用途不符")
            require(frame.startFrame == cursor < frame.endFrame, "故事板时间断开或重叠")
            for n, ms in [(cursor, beat.startMs), (frame.endFrame, beat.endMs)]:
                require(round(n * 1000 / board.fps) == item.t * 1000 + ms, "动作时间与故事板不符")
            cursor = frame.endFrame
        require(cursor == item.end * board.fps, "动作帧未覆盖本镜")
    require(cursor == board.duration * board.fps, "故事板时长不符")
    return board


def require_compiled(plan):
    """Formal inputs for indexed scenes. A draft cannot be substituted for this contract."""
    bound = CompiledPlan.model_validate(plan)
    validate_plan(plan)
    ids = set()
    order = []
    for group in bound.groups:
        original = group.shots[0]
        order.append(original.item)
        for candidate in (group, *group.alternatives):
            require(candidate.id not in ids, "重复生成组或试拍编号")
            ids.add(candidate.id)
            if candidate is not group:
                require(not candidate.alternatives, "不支持嵌套试拍")
                trial = candidate.shots[0]
                require((trial.part, trial.item, trial.staging.key, trial.staging.camera, candidate.seconds)
                        == (original.part, original.item, original.staging.key, original.staging.camera, group.seconds),
                        "试拍须与原镜的分集、镜头、机位和时长一致")
                validate_plan({**plan, "groups": [candidate.model_dump(mode="json")]})
            text = "\n".join([candidate.prefix, *(s.text for s in candidate.shots), candidate.suffix])
            require(hashlib.sha256(text.encode()).hexdigest() == candidate.promptSha256, "Prompt 原文摘要不符")
            for shot, body in zip(candidate.shots,candidate.promptSpec.shots,strict=True):
                people = {a.name for a in body.actors} | {line.speaker for line in body.dialogue}
                require(set(shot.characterPackages) == people, f"{body.key} 角色选包未覆盖入画者和发言人")
            if candidate.promptSpec.mode == "scene":
                require(bool(candidate.space), "缺空间校准")
                for shot in candidate.shots:
                    require(bool(shot.overhead) and shot.overhead.get("referenceUse") == "preview-only",
                            f"{shot.staging.key} 缺本地俯视核对图")
    require(order == list(range(1,len(order)+1)), "镜头顺序或覆盖错误")
    return bound


def require(ok, message):
    if not ok:
        raise ValueError(message)


def span(row):
    return f"{row.startMs/1000:g}–{row.endMs/1000:g}秒"


def render(spec: Prompt, uploads: Uploads):
    refs = uploads.inputs
    mapping = "、".join(f"{r.asset}=>{r.tag}" for r in refs)
    usage = "\n".join(f"  {r.asset}：{r.usage}" for r in refs)
    prefix = "\n".join([spec.id, SOUND, f"时长：{spec.seconds}秒", f"比例：{spec.ratio}",
                        "参考：" + (mapping or "无"), "参考用法：" + ("\n" + usage if usage else "无")])
    bodies = []
    for shot in spec.shots:
        cast = []
        for a in shot.actors:
            assets = "、".join(r.asset for r in refs if r.character == a.name)
            cast.append(f"  {a.name}（{a.marker}，{assets or '无外部参考'}）：{a.appearance}{a.performance}")
        lines = [f"  {span(b)} {b.speaker}（{'画外音，' if b.voiceOver else ''}{b.delivery}）：{b.words}" for b in shot.dialogue]
        lip_sync = "普通话自然语速，仅标明的说话人逐字对口型，其他人不跟读。" if lines else "无人开口。"
        if any(b.voiceOver for b in shot.dialogue):
            lip_sync = "画外音、心声及回忆段落，画内所有人闭口；只有标为现场对白的部分由本人逐字对口型。"
        bodies.append("\n".join([
            "镜号：" + shot.key, "人物：" + ("\n" + "\n".join(cast) if cast else "空镜，无人入画。"),
            "场景：" + shot.scene, "画面：第0秒，" + shot.frameZero,
            "走位：" + (f"按{shot.positionReference}定位。" if shot.positionReference else "") + shot.positions,
            *(f"  {span(b)} {b.movement}" for b in shot.beats),
            "动作：", *(f"  {span(b)} {b.action}" for b in shot.beats),
            "镜头：" + shot.camera, "光线：" + shot.light, "现场声：" + shot.sound,
            "台词：" + ("\n" + "\n".join(lines) if lines else "无对白，无旁白。"),
            "口型：" + lip_sync,
            "收尾：" + shot.endFrame]))
    suffix = "\n".join(["风格：" + spec.style, "负面词：" + "、".join(spec.negatives),
                        "要求：" + spec.requirements, SOUND])
    return prefix, bodies, suffix


def validate_timing(spec: Prompt):
    names, speakers = set(), set()
    cursor = 0
    for shot in spec.shots:
        cast = {a.name for a in shot.actors}
        names.update(cast)
        require(len(cast) == len(shot.actors) == len({a.marker for a in shot.actors}), "人物或定位标识重复")
        last = cursor
        for b in shot.beats:
            require(cursor == b.startMs < b.endMs, f"{shot.key} 动作时间断开、重叠或倒置")
            cursor = b.endMs
        for line in shot.dialogue:
            require(last <= line.startMs < line.endMs <= cursor, f"{shot.key} 台词越界或重叠")
            require(line.speaker in cast or line.voiceOver, f"{shot.key} 未入画发言人须标明画外音")
            require(not re.search(r"〔待配音〕|（心声）|（回忆）|（暂用字幕）", line.words),
                    f"{shot.key} 台词含制作或表演标记")
            last = line.endMs
            speakers.add(line.speaker)
    require(cursor == spec.seconds * 1000, "动作未覆盖完整生成时长")
    require(len({s.key for s in spec.shots}) == len(spec.shots), "镜号重复")
    return names, speakers


def validate_uploads(uploads: Uploads):
    refs = uploads.inputs
    counted = Counter()
    for field in ("asset", "path", "sha256", "tag"):
        require(len({getattr(r, field) for r in refs}) == len(refs), f"参考 {field} 重复")
    for r in refs:
        counted[r.kind] += 1
        require(r.tag == f"@{KINDS[r.kind]}{counted[r.kind]}", f"{r.asset} 标签错序")
        require(PURPOSE[r.slot] == r.purpose, f"{r.asset} 用途不符")
        allowed = ({"audio"} if r.slot in ("voice", "ambience") else
                   {"image", "video"} if r.slot in ("motion", "continuity", "blocking", "style") else {"image"})
        require(r.kind in allowed, f"{r.asset} 媒体类型不符")
        expected = ["开心", "悲伤", "愤怒"] if r.slot == "card" else []
        require(r.emotions == expected, f"{r.asset} 表情顺序不符")
        path = Path(r.path)
        require(not path.is_absolute() and ".." not in path.parts and path.name == r.name, f"{r.asset} 上传路径错误")
        extensions = {"image": {".png", ".jpg", ".jpeg", ".webp", ".avif"},
                      "audio": {".mp3", ".wav", ".aac", ".m4a", ".flac", ".ogg"},
                      "video": {".mp4", ".mov", ".webm", ".mkv"}}
        require(path.suffix.lower() in extensions[r.kind], f"{r.asset} 文件类型不符")
    require(counted["image"] <= 9, "单组图片超过 9 张")


CHECKS = ("Prompt Schema", "上传参考 Schema")


class ValidationFailure(ValueError):
    def __init__(self, checks):
        self.checks = checks
        super().__init__("；".join(f"{c['label']}：{c['reason']}" for c in checks if c.get("reason")))


def validate_pair(spec: Prompt, uploads: Uploads):
    validate_uploads(uploads)
    refs = uploads.inputs
    slots = Counter((r.slot, r.character) for r in refs)
    names, speakers = validate_timing(spec)
    require(bool(refs) == (spec.mode != "textOnly"), "纯文本模式与原件不符")
    if spec.mode == "insert":
        require(not names and not speakers, "人物或对白镜头不能按空镜提交")
    if spec.mode == "scene":
        for slot in ("plate", "overhead", "blocking"):
            require(slots[slot, None] == 1, f"缺少或重复空间参考 {slot}")
        for name in names:
            require(slots["card", name] == 1, f"{name} 缺少或重复人物整卡")
        for name in speakers:
            require(slots["voice", name] == 1, f"{name} 缺少或重复声样")
    for r in refs:
        if r.slot in ("card", "voice"):
            require(r.character in (speakers if r.slot == "voice" else names), f"{r.asset} 角色不符")
        else:
            require(r.character is None, f"{r.asset} 场景参考不绑定个人")


def validation_report(plan):
    """Recompute both columns from the supplied plan. Never trust saved status flags."""
    results = [dict(label=label, status="passed") for label in CHECKS]

    def fail(index, reason):
        if results[index]["status"] != "failed":
            results[index].update(status="failed", reason=reason)

    groups = plan.get("groups")
    if plan.get("schemaVersion") != VERSION or not isinstance(groups, list) or not groups:
        for i in range(2):
            fail(i, "需提供 seedance-inputs/v1 结构化输入和生成组")
        return results

    ids, bindings = set(), {}
    for group in groups:
        if not isinstance(group, dict):
            for i in range(2):
                fail(i, "无效生成组")
            continue
        gid = group.get("id", "?")
        spec = None
        try:
            spec = Prompt.model_validate(group.get("promptSpec"))
            validate_timing(spec)
            require(spec.id not in ids, "Prompt 编号重复")
            ids.add(spec.id)
            require(type(group["seconds"]) is int and spec.seconds == group["seconds"]
                    and re.findall(r"\b\d+:\d+\b", plan["format"]) == [spec.ratio],
                    "时长或画幅不符")
            require(len(spec.shots) == len(group["shots"]), "分镜数不符")
            for draft, shot in zip(spec.shots, group["shots"]):
                stage = shot["staging"]
                require(draft.key == stage["key"] and draft.positions == stage["positions"], "镜号或走位不符")
                changes = stage.get("changes", {})
                require(isinstance(changes, dict), "支撑变化必须按人物登记")
                for person, change in changes.items():
                    require(person in stage.get("contacts", {}) and change in draft.positions,
                            "支撑变化必须绑定人物并写入走位")
                if draft.positionReference or str(stage.get("view", "")).startswith("@"):
                    require(stage.get("view")==draft.positionReference and
                            any(r.get("slot")=="blocking" and r.get("tag")==draft.positionReference
                                for r in group["inputs"] if isinstance(r,dict)), "走位编号未绑定带景位置参考")
        except (ValueError, KeyError, TypeError) as exc:
            fail(0, f"{gid}：{str(exc).splitlines()[0]}")
        try:
            uploads = Uploads.model_validate({"inputs": group["inputs"]})
            if spec is None:
                validate_uploads(uploads)
                if results[1]["status"] == "passed":
                    results[1].update(status="pending", reason="待 Prompt 修复后核对人物与参考")
                continue
            validate_pair(spec, uploads)
            for ref in uploads.inputs:
                binding = (ref.assetVersion, ref.path, ref.kind, ref.slot, ref.character, ref.sha256)
                require(bindings.setdefault(ref.asset, binding) == binding,
                        f"{ref.asset} 跨组指向了不同的原件、角色或用途")
            if spec.mode == "scene":
                mapping = {"plate": "plate", "overhead": "camera", "blocking": "figures"}
                views = {mapping[r.slot]: r.sha256 for r in uploads.inputs if r.slot in mapping}
                for shot in group["shots"]:
                    require(shot.get("inputViews") == views, "空间图与镜头不符")
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            fail(1, f"{gid}：{str(exc).splitlines()[0]}")
            if results[0]["status"] == "passed":
                results[0].update(status="pending", reason="待上传参考修复后核对原文")
            continue
        try:
            prefix, bodies, suffix = render(spec, uploads)
            require((prefix, bodies, suffix) == (group["prefix"], [s["text"] for s in group["shots"]],
                                                group["suffix"]), "提示词与结构化原稿不一致")
        except (ValueError, KeyError, TypeError) as exc:
            fail(0, f"{gid}：{exc}")
    return results


def validate_plan(plan):
    checks = validation_report(plan)
    if any(check["status"] != "passed" for check in checks):
        raise ValidationFailure(checks)
    return checks


SCHEMAS = {"prompt": Prompt, "references": Uploads, "compiled": CompiledPlan, "storyboard": StoryboardPreview}
DIRECTORY = Path(__file__).resolve().parent / "schemas"


def schema(name):
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            **SCHEMAS[name].model_json_schema()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--schema", choices=SCHEMAS)
    mode.add_argument("--export", action="store_true")
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.export:
        DIRECTORY.mkdir(exist_ok=True)
        for name in SCHEMAS:
            (DIRECTORY / f"seedance-{name}.schema.json").write_text(
                json.dumps(schema(name), ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    elif args.schema:
        print(json.dumps(schema(args.schema), ensure_ascii=False, indent=2))
    else:
        try:
            data = json.loads(args.check.read_bytes())
            require_compiled(data["seedance"])
            if "storyboardSchema" in data:
                require_storyboard(data)
        except (ValueError, OSError, TypeError, KeyError) as exc:
            parser.error(str(exc))
        print("正式输入结构通过。逐镜原件和场次绑定仍须运行 python -m tools.seedance_audit <集目录>。")
