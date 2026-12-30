"""逐场选包表。只解析已选编号，不从候选素材推断可提交状态。"""
from __future__ import annotations
import hashlib
import json
from typing import Literal
from pathlib import Path
from pydantic import Field, model_validator
from tools.asset_registry import AssetStandard, Base, ID, Label, SHA, Link, DraftPackage, registry, verify_file
from tools.environment_review import LABEL as FIELD_CHECK

FILE = "_internal/scene_assets.json"


import re
import subprocess
from typing import Annotated
from pydantic import StringConstraints

# Actual camera coordinates in metres, using Blender's Z-up convention.
Vector3 = Annotated[list[float],Field(min_length=3,max_length=3)]
class StageBinding(Base):
    instance: ID
    blender: Link


class Camera(Base):
    name: ID
    eye: Vector3
    target: Vector3
    lensMm: float = Field(gt=0,allow_inf_nan=False)
    sensorMm: float = Field(gt=0,allow_inf_nan=False)

    @model_validator(mode="after")
    def direction(self):
        import math
        if self.eye==self.target or not all(map(math.isfinite,self.eye+self.target)):
            raise ValueError("无效机位")
        return self


class Marker(Base):
    subject: Label
    color: Annotated[str,StringConstraints(pattern="^#[a-fA-F0-9]{6}$")]
    shape: Label
    position: Vector3
    facing: float = Field(ge=0,lt=360)


class PlateReceipt(Base):
    shot: ID
    instance: ID
    camera: Camera
    master: Link
    blender: Link
    projection: Link
    provider: Label
    requestId: Label
    outputSha256: SHA
    review: Literal["写实与空间已复核"]
    reviewer: Label


class ShotSpace(Base):
    camera: Camera
    projection: Link
    generation: Link
    blocking: Link
    overhead: Link
    markers: list[Marker] = Field(min_length=1)
    firstFrame: Link | None = None
    unityMotion: Link | None = None
    unityRecord: Link | None = None

    @model_validator(mode="after")
    def markers_unique(self):
        if (len({m.subject for m in self.markers})!=len(self.markers) or
                len({(m.color.lower(),m.shape) for m in self.markers})!=len(self.markers)):
            raise ValueError("人物和关键物须有唯一的颜色形状标识")
        return self


class MotionRecord(Base):
    engine: Literal["Unity"]
    shot: ID
    instance: ID
    blender: Link
    camera: Camera
    outputSha256: SHA
    scene: Label
    durationMs: int = Field(gt=0)


def action_type(text):
    if re.search("挥掌|挡鞭|腾空举刀|劈落|剑法演示|举剑|急刺|出掌|横斩|迎击|飞踢|抬腕接剑|逼退|刀光|打中|回旋踢|破阵|穿云掌|对打|斗剑|挡剑|横扫|掌心火|攻防|武打|搏斗|交手|格挡|挥剑|劈砍|刺向|刀剑|对剑|打斗|出拳|踢击|迎战|交锋|挥刀|拔剑|斩击|砍向|打飞|剑气|御剑|出剑|挥鞭|攻向|厮杀|反击|追杀|持剑|打伤|中剑|击退|受击|打戏",text):
        return "武打"
    if re.search("追逐|落雷|石像倒塌|砸碎|岩崩|追逃|轻功|登剑|御风|乘剑|越崖|蹬地|石屑飞起|塌陷|越过屋脊|越窗|翻滚|翻身跃|翻越|纵身|旋身|腾空|坠落|跌落|冲刺|疾跑|飞跃|飞扑|跳下|跃下|掠过|施法|追赶|闪避|躲闪|撞倒|撞飞|爆炸|摔倒|飞身|追打|起跳|水上飘|复杂动作",text):
        return "复杂动作"
    return "普通"


class LocationCue(Base):
    """First source frame on which the destination can be identified."""
    frame: int = Field(ge=1)
    home: ID
    kind: Literal["硬切", "连续跟拍"]
    evidence: Label


class RecordedRoute(Base):
    """Only existing edits have a source timeline. A re-shoot needs its own plate."""
    sourceSha256: SHA
    cues: list[LocationCue] = Field(min_length=1)


class EnvironmentUse(Base):
    recordedRoute: RecordedRoute | None = None
    production: ShotSpace | None = None
    home: ID
    master: Link
    plate: Link
    method: Literal["直接","裁切","换机位","待核对","写实生成"]
    source: Link | None
    framing: list[list[float]] | None = None
    review: dict[Literal["材质","建筑","陈设","光线"],Label] | None = None

    @model_validator(mode="after")
    def proof(self):
        if self.recordedRoute:
            previous, room = 0, self.home
            for cue in self.recordedRoute.cues:
                if cue.frame <= previous or cue.home == room:
                    raise ValueError("片内跨空间须按原片帧号递增且确实更换空间")
                previous, room = cue.frame, cue.home
        if self.method == "裁切" and (not self.framing or len(self.framing)!=2 or
                any(len(pair)!=2 for pair in self.framing) or
                any(b<=a for a,b in zip(*self.framing))):
            raise ValueError("缺少裁切范围")
        if self.review is not None and len(self.review)!=4:
            raise ValueError("换机位必须逐项复核材质、建筑、陈设、光线")
        return self


class Selection(Base):
    productionKey: ID
    actionType: Literal["普通","复杂动作","武打"]
    environment: EnvironmentUse
    id: ID
    title: Label
    characterPackages: dict[Label, ID]
    speakers: list[Label]
    references: list[Link]
    unresolved: list[Label]

    @model_validator(mode="after")
    def unique(self):
        if len(set(self.speakers)) != len(self.speakers) or set(self.speakers)-self.characterPackages.keys():
            raise ValueError("发言人缺包或重复")
        if len({r.id for r in self.references}) != len(self.references):
            raise ValueError("重复参考")
        return self


class SceneAssets(Base):
    stage: StageBinding
    # Historical chapters may intercut locations. Each uninterrupted unit has one project.
    cuts: dict[ID, StageBinding] = Field(default_factory=dict)

    def unit(self, shot_id):
        binding=self.stage
        first=self.shots[0].id
        for s in self.shots:
            if s.id in self.cuts:
                first,binding=s.id,self.cuts[s.id]
            if s.id==shot_id:
                return first,binding
        raise ValueError("拍摄场次没有该镜")


    part: ID
    title: Label
    sheet: Label
    sha256: SHA
    shots: list[Selection] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self):
        if set(self.cuts)-{s.id for s in self.shots[1:]}:
            raise ValueError("转场须绑定后续镜头")
        if len({s.id for s in self.shots}) != len(self.shots):
            raise ValueError("重复镜号")
        return self


class EpisodeAssets(Base):
    assetStandard: AssetStandard
    numbering: Literal["local-v1"]
    episode: ID
    drama: ID
    scenes: dict[ID, SceneAssets] = Field(min_length=1)

    @model_validator(mode="after")
    def distinct_scenes(self):
        counts = {}
        backgrounds = set()
        for key, scene in self.scenes.items():
            counts[scene.part] = counts.get(scene.part, 0) + 1
            if key != f"{scene.part}_s{counts[scene.part]}" or any(
                    shot.id != f"st{i}" for i, shot in enumerate(scene.shots, 1)):
                raise ValueError(f"{key} 每集场次、每场镜号须从 1 连续排列")
            for shot in scene.shots:
                if shot.productionKey != key + "_" + shot.id:
                    raise ValueError(f"{key} 镜头归属不符")
                if shot.environment.plate not in shot.references:
                    raise ValueError(f"{key} 每镜必须绑定环境主页和本镜背景")
                if shot.environment.production:
                    if shot.environment.plate.sha256 in backgrounds:
                        raise ValueError("写实背景须逐镜独立生成")
                    backgrounds.add(shot.environment.plate.sha256)
        return self


def load(episode):
    doc = EpisodeAssets.model_validate_json((episode / FILE).read_bytes())
    if (doc.drama,doc.episode) != (episode.parent.parent.name,episode.name):
        raise ValueError("选包表归属错误")
    return doc


def sheet_revision(sheet):
    """Revision format used by local-v1 series (independent of JSON indentation)."""
    body = {k: v for k, v in sheet.items() if k != "revision"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def board_references(sheet):
    """Only the editable shot board owns these pointers. Takes keep their original inputs."""
    editions = sheet.get("variants", [])
    if len(editions) != 1 or sheet.get("takes"):
        return {}
    board = editions[0]
    if board.get("id") != "board" or board.get("reviewed") or board.get("adopted"):
        return {}
    refs = {}
    for shot in board["shots"]:
        matches = [r for r in shot.get("references", []) if r.get("role") == "空间参考"]
        if len(matches) > 1:
            raise ValueError(f"{shot['id']} 存在多个空间参考")
        if matches:
            refs[shot["id"]] = matches[0]
    return refs


def board_backgrounds(refs):
    """Compose the scene-level spatial reference groups from each shot, in shot order."""
    grouped = {}
    for sid, ref in refs.items():
        group = grouped.setdefault(ref["path"], dict(image=ref["path"], name=ref["name"], shots=[]))
        if group["name"] != ref["name"]:
            raise ValueError(f"{sid} 同一个空间参考出现不同名称")
        group["shots"].append(sid)
    return list(grouped.values())


def check_sheet(episode, key, scene, *, series_index=None):
    folder = (episode / "_internal/scene_shots").resolve()
    path = (folder / scene.sheet).resolve()
    if not folder.is_relative_to(episode.resolve()) or not path.is_relative_to(folder):
        raise ValueError(f"{key} 分镜路径越界")
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != scene.sha256:
        raise ValueError(f"{key} 分镜变更，请复核选包")
    data = json.loads(blob)
    if not key.startswith(scene.part + "_"):
        raise ValueError(f"{key} 缺少分集归属")
    editions = data.get("variants", [data])
    if not editions or any(
        any(row["id"] != f"st{i}" for i, row in enumerate(edition["shots"], 1))
        for edition in editions
    ):
        raise ValueError(f"{key} 版本镜号不连续")
    if "variants" in data:
        series_path = folder / "series.json"
        if not series_path.is_file() or data.get("part") != scene.part:
            raise ValueError(f"{key} 场次索引或分集归属缺失")
        series = series_index if series_index is not None else json.loads(series_path.read_bytes())
        rows = [row for row in series["scenes"] if (row.get("part"), row["id"]) == (scene.part, data["id"])]
        if (series.get("numbering") != "local-v1" or len(rows) != 1
                or rows[0].get("revision") != data.get("revision") or rows[0].get("count") != len(scene.shots)
                or data.get("revision") != sheet_revision(data)):
            raise ValueError(f"{key} 场次索引或版本与选包不一致")
        refs = board_references(data)
        if refs and (len(refs) != len(scene.shots) or editions[0].get("backgrounds") != board_backgrounds(refs)):
            raise ValueError(f"{key} 本场背景与逐镜空间参考不一致")
    variant = editions[0]
    if (data["id"] != key.removeprefix(scene.part+"_") or data.get("part",episode.name) != scene.part
            or [a["id"] for a in variant["shots"]] != [s.id for s in scene.shots]):
        raise ValueError(f"{key} 选包与镜头顺序不符")
    return data


def check_selection(episode, groups):
    if not (episode / FILE).is_file():
        raise ValueError("缺少逐场选包表 scene_assets.json")
    doc = load(episode)
    check_coverage(episode, doc)
    checked = set()
    reg = registry(episode.parent.parent)
    reports={}
    internal=set()
    for home in reg.environments.values():
        for env in [home,*home.variants.values()]:
            internal.update(a.sha256 for a in (env.master,*env.views.values()) if a)
    internal.update(s.environment.production.projection.sha256 for scene in doc.scenes.values()
                    for s in scene.shots if s.environment and s.environment.production)
    for group in groups:
        required=set()
        units=set()
        if any(r.get("sha256") in internal for r in group["inputs"]):
            raise ValueError("母图、空间校核图、三维投影禁止直传")

        selected = set()
        for shot, body in zip(group["shots"],group["promptSpec"]["shots"],strict=True):
            key = body["key"].removeprefix("ep"+str(int(episode.name[2:]))+"_")
            sid,_,st = key.partition("_")
            sid = shot.get("part","")+"_"+sid
            if sid not in doc.scenes:
                raise ValueError(f"{key} 未登记场次选包")
            scene = doc.scenes[sid]
            if shot.get("part",scene.part) != scene.part:
                raise ValueError(f"{key} 分集与选包不符")
            if sid not in checked:
                check_sheet(episode,sid,scene)
                checked.add(sid)
            pick = next((s for s in scene.shots if s.id == st),None)
            if (not pick or pick.unresolved or pick.characterPackages != shot.get("characterPackages",{})
                    or set(pick.speakers) != {x["speaker"] for x in body["dialogue"]}):
                raise ValueError(f"{key} 角色包或发言人与逐场选择不符，需复核")
            if sid not in reports:
                reports[sid]=environment_report(episode.parents[3],episode,reg,scene)
            first,binding=scene.unit(st)
            units.add((sid,first))
            if len(units)>1:
                raise ValueError("跨拍摄场次不得合为同一生成组")
            info=reports[sid].get(st)
            if not info or info["reason"]:
                raise ValueError(f"{sid}_{st} "+(info["reason"] if info else "缺环境实例"))
            use=pick.environment
            proof=use.production
            if action_type(json.dumps(body,ensure_ascii=False))!="普通" and not proof.unityMotion:
                raise ValueError("动作描述要求 Unity 预演")
            if proof.unityMotion and not any(r.get("asset")==proof.unityMotion.id and r.get("kind")=="video"
                    for r in group["inputs"]):
                raise ValueError("实际上传缺少 Unity 视频")
            for link in (use.plate,proof.overhead,proof.blocking,proof.firstFrame,proof.unityMotion):
                if link:
                    if link not in pick.references:
                        raise ValueError("空间输入不在逐镜选包中")
                    required.add(link.id)
            if not any(ref.get("asset")==proof.blocking.id and ref.get("tag")==body.get("positionReference")
                       for ref in group["inputs"]):
                raise ValueError("提示词未指向同机位几何图")
            selected.update((ref.id, ref.version, ref.sha256) for ref in pick.references)
        actual=[r.get("asset") for r in group["inputs"] if r.get("slot") in ("plate","overhead","blocking","firstFrame","motion")]
        if set(actual)!=required or len(actual)!=len(required):
            raise ValueError("实际上传的环境、首帧或动作参考与逐镜绑定不符")
        for ref in group.get("inputs", []):
            if ref.get("slot") in {"plate", "overhead", "blocking", "prop"} and (
                    ref.get("asset"), ref.get("assetVersion"), ref.get("sha256")) not in selected:
                raise ValueError(f"{key} 空间图或道具与本场选定的原件不符")
    return reg


def review_plan(root, episode, key, *, doc=None, reg=None, checked=None):
    doc = doc or load(episode)
    scene = doc.scenes[key]
    check_sheet(episode,key,scene)
    reg = reg or registry(episode.parent.parent)
    packages = {p.id:p for p in reg.packages}
    assets = {a.id:a for a in reg.assets}
    rows = []
    if checked is None:
        checked = set()
    for shot in scene.shots:
        missing, inputs = list(shot.unresolved), []
        def show(link, role):
            a = assets[link.id]
            if (link.version,link.sha256) != (a.version,a.sha256) or a.status == "retired":
                raise ValueError(f"{a.id} 已失效")
            if a.id not in checked:
                verify_file(root,a)
                checked.add(a.id)
            if a.kind in ("image","audio","video"):
                inputs.append(dict(asset=a.id,assetVersion=a.version,path=a.path,sha256=a.sha256,
                    name=Path(a.path).name,kind=a.kind,tag="参考 "+str(len(inputs)+1),role=role))
        for name, pid in shot.characterPackages.items():
            p = packages[pid]
            if p.character != name or p.status not in ("current","pending"):
                raise ValueError(f"{pid} 角色包归属或状态不符")
            for link in (p.voice, getattr(p, "portrait", None)):
                if link and link.id not in checked:
                    verify_file(root, assets[link.id])
                    checked.add(link.id)
            if isinstance(p,DraftPackage):
                gaps = ["三表情整卡"]
                if p.views:
                    show(p.views,name+" · 候选三视图")
                else:
                    gaps.append("三视图")
                if not p.portrait:
                    gaps.append("定妆照")
                if not p.voice:
                    gaps.append("声样")
                missing.append(name+"缺"+"、".join(gaps))
            else:
                show(p.card,name+" · 整卡")
            if name in shot.speakers and p.voice:
                show(p.voice,name+" · "+("候选声样" if isinstance(p,DraftPackage) else "声样"))
        for link in shot.references:
            a = assets[link.id]
            sid = key.removeprefix(scene.part + "_")
            if a.character or (a.shot and a.shot != sid+"_"+shot.id):
                raise ValueError("镜头参考归属错误")
            show(link,a.title+" · 仅供核对")
        rows.append(dict(shot=shot.id.upper(),title=shot.title,packages=shot.characterPackages,
            inputs=inputs,group=key+"_"+shot.id,shared=1,seconds=0,prompt="",missing=missing))
    return dict(title=f"{scene.part.upper()} · {key.split('_')[-1].upper()} {scene.title}",draft=True,shots=rows,
        version=scene.sha256,validation=[dict(label=name,status="pending") for name in
        ("Prompt Schema","上传参考 Schema","角色包与资产指针")])


def check_coverage(episode, doc):
    folder = episode / "_internal/scene_shots"
    expected = []
    for file in ("index.json","series.json"):
        if (folder/file).exists():
            index = json.loads((folder/file).read_bytes())
            if index.get("numbering") != "local-v1":
                raise ValueError(f"{file} 缺少本地连续编号")
            for row in index["scenes"]:
                part = row.get("part", episode.name if file == "index.json" else None)
                expected.append((part, row["id"], row.get("count")))
    actual = [(sc.part, k.removeprefix(sc.part + "_"), len(sc.shots)) for k, sc in doc.scenes.items()]
    if not actual or expected != actual:
        raise ValueError("选包表与场次目录不一致")


def production_issues(root,scene,shot,env,table,resolve,extra=""):
    """Same fail-closed gate for historical review and actual upload."""
    failed={}
    use=shot.environment
    _,binding=scene.unit(shot.id)
    if (not binding or not env or env.instance!=binding.instance
            or env.blender!=binding.blender or env.status!="current" or env.gaps()):
        failed["场次实例与 Blender"]="跨场地须拆场或重新选实例" if not env else "实例未校准、版本不符或未验收"
    p=use.production if use else None
    complex_motion=shot.actionType in ("武打","复杂动作") or action_type(shot.title+extra)!="普通"
    if not shot.actionType:
        failed["动作分级与 Unity 预演"]="未登记动作分级"
    if complex_motion and not (p and p.unityMotion and p.unityRecord):
        failed["动作分级与 Unity 预演"]="武打或复杂动作缺同实例 Unity MP4 及导出记录"
    if not p or not env or not use:
        failed["本镜写实背景与来源"]="缺少写实生成凭证，禁止用母图、裁切或三维渲染代替"
        failed["俯视与带景几何标识"]="缺少同机位带景几何与俯视绑定"
        return failed
    def require(test,reason):
        if not test:raise ValueError(reason)
    def image(link,slot=None):
        a=resolve(link)
        require(a.kind=="image" and (not slot or a.slot==slot), "参考类型不符")
        return a
    try:
        plate=image(use.plate,"plate")
        source=image(p.projection)
        require(env.blender in source.sources and env.layout in source.sources,"机位投影未绑定布局和工程")
        require(use.method=="写实生成" and use.source and use.source in env.views.values() and use.review and
                plate.sources == [use.source] and plate.photo and plate.photo.instance==env.instance,
                "写实图只允许本环境已溯源的 Codex 原图为输入；投影仅作几何核对")
        rec=resolve(p.generation)
        require(rec.kind=="plan" and rec.path.endswith(".json"),"无生成记录")
        r=PlateReceipt.model_validate_json((root/rec.path).read_bytes())
        require((r.instance,r.camera,r.blender,r.master,r.projection,r.outputSha256)==
                (env.instance,p.camera,env.blender,env.master,p.projection,use.plate.sha256)
                and r.shot==shot.productionKey,"写实生成记录与镜头版本不符")
        require(r.provider==plate.photo.provider and r.requestId==plate.photo.requestId,
                "本镜 Codex 生成请求与原图回执不符")
        require(plate.sha256 not in {a.sha256 for a in (env.master,p.projection,*env.views.values()) if a},"原始图不得直传")
        from PIL import Image
        with Image.open(root/plate.path) as im:
            require(max(im.size)>=1280 and min(im.size)>=720,"背景不足 720p")
            im.verify()
        require(rec.status in ("current","source") and source.status in ("current","source"),"机位或生成凭证未生效")
        if p.firstFrame:
            frame=image(p.firstFrame,"firstFrame")
            require(use.plate in frame.sources and frame.sha256!=plate.sha256,"首帧缺少本镜写实背景来源")
    except (ValueError,KeyError,OSError) as ex:
        failed["本镜写实背景与来源"]=str(ex).splitlines()[0]
    try:
        geom=image(p.blocking,"blocking")
        overhead=image(p.overhead,"overhead")
        require(use.plate in geom.sources and p.projection in geom.sources and env.layout in overhead.sources,
                "几何图须叠加于本镜背景并使用同一机位，俯视须来自同版布局")
        require({m.subject for m in p.markers}.issuperset(shot.characterPackages),"缺人物标识")
        require(len({x.sha256 for x in (p.blocking,p.overhead,use.plate,p.projection)})==4,"空间参考重复")
        require(any(m.subject in env.anchors for m in p.markers),"未标识环境关键物")
    except (ValueError,KeyError,OSError) as ex:
        failed["俯视与带景几何标识"]=str(ex).splitlines()[0]
    if p.unityMotion or p.unityRecord:
        try:
            require(p.unityMotion and p.unityRecord,"动作预演与导出凭证须成对")
            video=resolve(p.unityMotion)
            log=resolve(p.unityRecord)
            require(video.kind=="video" and video.slot=="motion" and video.path.lower().endswith(".mp4")
                    and env.blender in video.sources and p.unityRecord in video.sources and log.kind=="plan",
                    "Unity 预演未绑定同版 Blender 和导出凭证")
            result=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
                "stream=width,height:format=duration","-of","json",str(root/video.path)],
                capture_output=True,timeout=15,check=True)
            probe=json.loads(result.stdout)
            require(probe.get("streams"),"预演缺少视频轨")
            data=MotionRecord.model_validate_json((root/log.path).read_bytes())
            require(abs(float(probe["format"]["duration"])*1000-data.durationMs)<100,"预演时长与导出记录不一致")
            require((data.instance,data.camera,data.blender,data.shot,data.outputSha256)==
                    (env.instance,p.camera,env.blender,shot.productionKey,video.sha256),"Unity 动作预演归属错误")
        except (ValueError,KeyError,OSError,subprocess.SubprocessError) as ex:
            failed["动作分级与 Unity 预演"]=str(ex).splitlines()[0]
    return failed


def recorded_cues(shot, sheet):
    """Check an edited clip's half-open frame range, without changing the source shot."""
    use = shot.environment
    if not use or not use.recordedRoute:
        return []
    route = use.recordedRoute
    spans = [s for s in sheet.get("shots", []) if s.get("id") == shot.id]
    if route.sourceSha256 != sheet.get("sha") or len(spans) != 1:
        raise ValueError(f"{shot.id} 接戏标记未对应原片版本或镜号")
    start, stop = spans[0].get("start"), spans[0].get("end")
    if (type(start) is not int or type(stop) is not int or start < 0
            or not all(start < c.frame < stop for c in route.cues)):
        raise ValueError(f"{shot.id} 接戏帧超出本镜区间")
    return route.cues


def cue_home(reg, binding, cue):
    home = reg.environments.get(cue.home)
    state = home.select(binding.instance) if home and binding else None
    building = reg.buildings.get(binding.instance) if binding else None
    if not (state and building and state.blender == binding.blender == building.blender
            and cue.home in building.cameras):
        raise ValueError(f"第 {cue.frame} 帧所接环境不在同一实例或缺少机位")
    space = reg._space_ids.get((building.site, home.area))
    if not space:
        raise ValueError(f"第 {cue.frame} 帧所接机位没有对应空间")
    return space, state


def shot_space(reg,scene,shot):
    use=shot.environment
    _,binding=scene.unit(shot.id)
    home=reg.environments.get(use.home) if use else None
    state=home.select(binding.instance) if home and binding else None
    building=reg.buildings.get(binding.instance) if binding else None
    if (not state or not building or state.master!=use.master or state.blender!=binding.blender
            or building.blender!=binding.blender or use.home not in building.cameras):
        raise ValueError(f"{shot.id} 镜头缺少有效的空间、实例或机位绑定")
    key=reg._space_ids.get((building.site,home.area))
    if not key:
        raise ValueError(f"{shot.id} 机位没有对应空间")
    if use.recordedRoute:
        for cue in use.recordedRoute.cues:
            cue_home(reg, binding, cue)
    return key


def environment_report(root, episode, reg, scene, checked=None):
    """A historical camera view can be displayed without granting permission to render."""
    if reg.schemaVersion != "drama-assets/v2":
        raise ValueError("环境资产标准已回退")
    assets = {a.id:a for a in reg.assets}
    # Only the selected, validated registry owns the camera and its master.
    # Review annotations may be missing, stale or abbreviated.
    board_refs = {}
    timeline = {}
    if getattr(reg, "_spatial", None) and getattr(scene, "sheet", None):
        folder = (episode / "_internal/scene_shots").resolve()
        path = (folder / scene.sheet).resolve()
        if not path.is_relative_to(folder):
            raise ValueError("场次分镜路径越界")
        timeline = json.loads(path.read_bytes())
        board_refs = board_references(timeline)
    checked = set() if checked is None else checked
    def resolve(link):
        a = assets[link.id]
        if (a.version,a.sha256) != (link.version,link.sha256) or a.status=="retired":
            raise ValueError(f"{link.id} 版本已失效")
        if a.id not in checked:
            verify_file(root,a)
            checked.add(a.id)
        return a

    result = {}
    for shot in scene.shots:
        use = shot.environment
        if not use or use.home not in reg.environments:
            raise ValueError(f"{shot.id} 镜头缺少环境资产，须先补齐")
        home_env = reg.environments[use.home]
        first,binding=scene.unit(shot.id)
        selected=home_env.select(binding.instance) if binding else None
        env=selected or home_env
        issues = []
        failures=production_issues(root,scene,shot,selected,assets,resolve)
        if env._field_review is not None:
            if not selected or selected.master != use.master or selected.blender != binding.blender:
                failures[FIELD_CHECK]="所选实例或母图已经变化"
            elif not selected._field_review["passed"]:
                failures[FIELD_CHECK]=selected._field_review["reason"]
        space=None
        destinations = []
        if getattr(reg,"_spatial",None):
            try:
                space=shot_space(reg,scene,shot)
                issues.extend(reg._spatial.gaps(space,binding.instance))
                for cue in recorded_cues(shot, timeline):
                    dest, state = cue_home(reg, binding, cue)
                    resolve(state.master)
                    resolve(state.layout)
                    issues.extend(reg._spatial.gaps(dest, binding.instance))
                    if state.status != "current" or state.gaps():
                        issues.append(f"第 {cue.frame} 帧所接环境包待审")
                    if state._field_review is not None and not state._field_review["passed"]:
                        failures[FIELD_CHECK] = f"第 {cue.frame} 帧所接环境仍待实景复核"
                    destinations.append(dict(deck=state.deck, card=state.card, title=state.title,
                                             space=dest, **cue.model_dump()))
                if destinations and use.production and any(c["kind"] == "硬切" for c in destinations):
                    issues.append("已拍镜头含硬切，重拍须拆镜并分别准备背景")
            except (ValueError, OSError, KeyError) as ex:
                issues.append(str(ex))
        if failures:
            issues.extend(failures.values())
        try:
            master = resolve(env.master)
            plate = resolve(use.plate)
            if use.master != env.master:
                issues.append("主页母图与选包版本不符")
            if shot.id in board_refs and board_refs[shot.id]["path"] != master.path:
                issues.append("分镜空间参考与所选实例母图不符")
            for link in env.views.values():
                if link: resolve(link)
            resolve(env.blender)
            resolve(env.layout)
            if env.inspection:
                resolve(env.inspection.evidence)
            if plate.slot!="plate" or use.plate not in shot.references:
                issues.append("镜头背景与选包不符")
            if use.method=="直接":
                if use.plate != env.master:
                    issues.append("直接引用须使用母图原件")
            elif not use.source or use.source not in plate.sources:
                issues.append("未绑定衍生来源")
            else:
                source = resolve(use.source)
                if source.sha256 != master.sha256 and use.source not in env.views.values():
                    issues.append("来源与主页母图不同，待对照")
                if use.method=="换机位" and not use.review:
                    issues.append("缺少换机位外观复核")
                if use.method=="待核对":
                    issues.append("未核对机位")
        except (OSError,KeyError,ValueError,IndexError) as exc:
            issues.append(str(exc).splitlines()[0])
        if env.status!="current" or env.gaps():
            issues.append("环境包待审")
        if issues and "场次实例与 Blender" not in failures and any(i not in failures.values() for i in issues):
            failures["场次实例与 Blender"]="；".join(issues)
        result[shot.id] = dict(deck=env.deck,card=env.card,title=env.title,space=space,
            instance=binding.instance if binding else None, unit=first, actionType=shot.actionType, checks=failures,
            method=use.method,version=env.master.version,gaps=env.release_gaps(assets),reason="；".join(issues))
        if destinations:
            result[shot.id]["locationCues"] = destinations
    return result


def audit(episode):
    root = episode.parents[3]
    doc = load(episode)
    reg = registry(episode.parent.parent)
    check_coverage(episode, doc)
    checked, pending, shots = set(), {}, 0
    for key in doc.scenes:
        plan = review_plan(root,episode,key,doc=doc,reg=reg,checked=checked)
        shots += len(plan["shots"])
        for row in plan["shots"]:
            if row["missing"]:
                pending[row["group"]] = row["missing"]
    return dict(scenes=len(doc.scenes),shots=shots,checkedAssets=len(checked),pending=pending)


def export_schemas(directory: Path) -> None:
    """导出选包和逐镜证据，供工作流页面和制作工具核对同一组定义。"""
    directory.mkdir(parents=True, exist_ok=True)
    for name, model in (
        ("scene-assets", EpisodeAssets),
        ("motion-record", MotionRecord),
        ("plate-receipt", PlateReceipt),
    ):
        path = directory / f"{name}.schema.json"
        content = json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n"
        path.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path, nargs="?")
    parser.add_argument("--export", action="store_true", help="导出逐场选包、动作记录与空镜凭据的 JSON Schema")
    args = parser.parse_args()
    if not args.episode and not args.export:
        parser.error("请指定集目录，或用 --export 导出契约")
    if args.export:
        export_schemas(Path(__file__).with_name("schemas"))
    if args.episode:
        report = audit(args.episode.resolve())
        print(json.dumps(report, ensure_ascii=False, indent=2))

