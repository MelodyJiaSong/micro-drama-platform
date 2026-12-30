"""剧级可寻址资产。唯一绑定使用资产编号、版本、内容摘要和直接来源。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import PrivateAttr, BaseModel, ConfigDict, Field, StringConstraints, model_validator

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "_internal/asset_registry.json"
AssetStandard = Literal["drama-assets/v2"]
ID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_一-龥.-]+$")]
SHA = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
TYPES = {"archive": {".zip"}, "image": {".png", ".jpg", ".webp", ".jpeg", ".avif"},
         "video": {".mp4", ".mov", ".mkv", ".webm"}, "audio": {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac"},
         "geometry": {".blend", ".glb", ".fbx", ".gltf", ".obj"}, "plan": {".toml", ".json"}}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024*1024), b""):
            h.update(data)
    return h.hexdigest()


class Base(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Link(Base):
    id: ID
    version: Label
    sha256: SHA


class PackageInfo(Base):
    id: ID
    characterId: ID
    character: Label
    stage: Label
    costume: Label
    version: ID


class DraftPackage(PackageInfo):
    status: Literal["pending"]
    portrait: Link | None
    views: Link | None
    voice: Link | None


class Inspection(Base):
    reviewer: Label
    evidence: Link
    fingerprint: SHA


def fingerprint(item):
    data = item.model_dump(mode="json",exclude={"inspection","status"})
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


class CharacterPackage(PackageInfo):
    card: Link
    voice: Link
    status: Literal["current", "candidate", "retired"]
    inspection: Inspection | None = None

    def gaps(self):
        if not self.inspection or self.inspection.fingerprint != fingerprint(self):
            return ["定妆与三视图身份核对","三种表情核对","声样回听"]
        return []

    portrait: Link
    views: Link
    expressions: Link
    angles: list[Literal["正面","侧面","背面"]] = Field(min_length=3, max_length=3)
    emotions: list[Literal["开心","悲伤","愤怒"]] = Field(min_length=3, max_length=3)

    @model_validator(mode="after")
    def complete(self):
        if len(set(self.angles)) != 3 or len(set(self.emotions)) != 3:
            raise ValueError("人物三视图或表情重复")
        return self


VIEWS = ("正向","反向","侧向","广角空间总览","俯视布局")
ViewName = Literal["正向","反向","侧向","广角空间总览","俯视布局"]


class CodexPhoto(Base):
    """原生高清横图。多轮改稿锚定本实例正向原图，状态变化逐角度追溯到同一空间的基准定装。"""
    provider: Literal["codex_imagegen"]
    operation: Literal["image_gen"]
    requestId: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
    instance: ID
    view: ViewName
    basis: Link | None = Field(default=None, description="多轮改稿的初始正向图。回执中的实际输入须全部按顺序登记在 sources。")
    stateSource: Link | None = Field(default=None, description="仅同场地同空间的状态变化可用。须与基准实例当前同角度定装及生成回执首图完全一致。")
    cameraSource: Link | None = Field(default=None, description="同实例、同一房间的其他机位首图，只能从主机位当前正向原图换角度，禁止另画一处空间。")
    width: Annotated[int, Field(ge=1280)]
    height: Annotated[int, Field(ge=720)]


class SpaceState(Base):
    _field_review: dict | None = PrivateAttr(default=None)
    model_config = ConfigDict(json_schema_extra={"if":{"properties":{"status":{"const":"current"}}},
        "then":{"properties":{"views":{"additionalProperties":{"type":"object"}}}}})
    instance: ID
    layout: Link
    inspection: Inspection | None = None
    deck: ID
    card: ID
    title: Label
    master: Link
    views: dict[ViewName,Link | None] = Field(min_length=5, max_length=5,
        description="五张独立高清 Codex 原图，禁止 Blender 截图、渲染和衍生图。待补项填 null，缺一禁止验收。",
        json_schema_extra={"required":list(VIEWS)})
    materials: list[Label] = Field(min_length=1)
    anchors: list[Label] = Field(min_length=1)
    blender: Link
    simulation: Literal["待建","粗模","已校准","受限"]
    limitations: Label
    status: Literal["pending","current","retired"]

    def gaps(self):
        missing = ["待补 Codex 高清图 · "+v for v in VIEWS if not self.views.get(v)]
        if not self.materials:
            missing.append("材质")
        if not self.anchors:
            missing.append("固定陈设")
        if self.simulation != "已校准" or not self.blender:
            missing.append("Blender 空间校准")
        if not self.inspection or self.inspection.fingerprint != fingerprint(self):
            missing.append("外观与空间验收")
        if self._field_review and not self._field_review["passed"]:
            missing.append(self._field_review["reason"])
        return missing

    def release_gaps(self, table):
        """A room's visual inspection is independent of the shared project's sign-off."""
        missing = self.gaps()
        if self.status == "retired":
            missing.append("此版本已停用")
        elif self.status != "current":
            def pending(ref):
                return ref is not None and table[ref.id].status not in ("source", "current")

            if pending(self.blender) or pending(self.layout):
                missing.append("共享实例工程与布局待签核")
            if pending(self.master) or any(pending(ref) for ref in self.views.values()):
                missing.append("环境定装待签核")
            if not missing:
                missing.append("环境版本待签核")
        return missing

    @model_validator(mode="after")
    def complete(self):
        if (self.simulation in ("粗模","已校准")) != bool(self.blender):
            raise ValueError("仿真状态和工程不一致")
        filled = [v.sha256 for v in self.views.values() if v]
        if len(set(filled)) != len(filled):
            raise ValueError("不同机位不得重复使用同一张图")
        if not self.materials or not self.anchors or len(self.views)!=5:
            raise ValueError(f"{self.card} 环境包缺少 " + "、".join(self.gaps()))
        if self.status=="current" and self.gaps():
            raise ValueError("环境实例未校准或验收已失效")
        return self


class Environment(SpaceState):
    area: ID
    areaTitle: Label
    variants: dict[ID, SpaceState] = Field(default_factory=dict)

    def select(self, key):
        return self if self.instance==key else self.variants.get(key)

    @model_validator(mode="after")
    def versions(self):
        for key, state in self.variants.items():
            if key==self.instance or key!=state.instance or state.card!=self.card or state.deck!=self.deck:
                raise ValueError("环境变体归属错误")
            if state.blender.sha256 == self.blender.sha256:
                raise ValueError("不同实例必须使用独立 Blender 工程")
        return self


class Asset(Link):
    photo: CodexPhoto | None = None
    variant: ID | None = None
    subject: ID
    category: Literal["角色", "背景", "道具", "声音", "镜头", "动作", "其他"]
    title: Label
    kind: Literal["image", "audio", "video", "geometry", "plan", "archive"]
    slot: Literal["card", "portrait", "views", "expressions", "voice", "overhead", "blocking",
                  "plate", "prop", "motion", "style", "continuity", "ambience", "firstFrame",
                  "geometry", "plan", "source", "alternate"]
    status: Literal["source", "candidate", "current", "retired"]
    path: Label
    sources: list[Link]
    shot: ID | None = None
    character: Label | None = None

    @model_validator(mode="after")
    def typed(self):
        path = Path(self.path)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in TYPES[self.kind]:
            raise ValueError(f"{self.id} 路径或类型不符")
        if self.slot in ("card", "views", "expressions", "portrait", "voice") and not self.character:
            raise ValueError(f"{self.id} 缺少人物归属")
        if self.slot in ("card","views","expressions","portrait","voice") and self.category != "角色":
            raise ValueError("人物包素材必须归入角色")
        if self.slot in ("voice", "ambience") and self.kind != "audio":
            raise ValueError("声样必须是音频")
        if self.slot in ("card","views","portrait","expressions","plate","overhead","firstFrame") and self.kind != "image":
            raise ValueError("图像资产类型不符")
        if self.slot in ("blocking","style","continuity","motion") and self.kind not in ("image","video"):
            raise ValueError("视觉参考类型不符")
        if self.slot in ("plan","geometry") and self.slot != self.kind:
            raise ValueError("工程类型不符")
        if self.slot == "prop" and self.kind != "image":
            raise ValueError("道具参考必须为图像")
        if self.slot in ("overhead","blocking") and not self.shot:
            raise ValueError("必须指定对应机位")
        if len({s.id for s in self.sources}) != len(self.sources):
            raise ValueError("直接来源重复")
        return self


class Building(Base):
    """一个地点状态一份独立的完整场地文件，区域与机位共用该实例。"""
    site: ID
    scene: Label
    state: Label
    title: Label
    blender: Link
    layout: Link
    cameras: dict[ID, ID] = Field(min_length=1)


SPACES = "_internal/environment_spaces.json"
Metric = Annotated[float,Field(allow_inf_nan=False)]
Point = Annotated[list[Metric],Field(min_length=3,max_length=3)]


class Placement(Base):
    """父级局部米制坐标。绕 Z 轴旋转，东 X 北 Y 上 Z。"""
    origin: Point
    yaw: Metric
    size: Point

    @model_validator(mode="after")
    def dimensions(self):
        if min(self.size)<=0:
            raise ValueError("空间尺寸须为正数")
        return self


class DetailLevels(Base):
    LOD0: Link | None
    LOD1: Link | None
    LOD2: Link | None
    LOD3: Link | None


class SpatialState(Base):
    project: Link
    inherits: ID | None
    lod: DetailLevels
    evidence: Link | None


class SpaceNode(Base):
    parent: ID | None
    title: Label
    kind: Literal["世界","地域","城镇","街区","街道","庭院","建筑","楼层","房间","室外","通道","场地","洞穴"]
    site: ID | None
    area: ID | None
    placement: Placement | None
    collections: dict[ID,Label] = Field(default_factory=dict)
    modules: list[Link] = Field(default_factory=list)
    observed: Label | None = None
    design: Label | None = None
    built: Label | None = None
    reference: Label | None = None
    states: dict[ID,SpatialState] = Field(default_factory=dict)


class Passage(Base):
    start: ID
    end: ID
    kind: Literal["门","楼梯","路","通道","窗"]
    startPoint: Point | None
    endPoint: Point | None
    width: Annotated[Metric,Field(gt=0)] | None
    height: Annotated[Metric,Field(gt=0)] | None
    evidence: Link | None


class SpatialCatalog(Base):
    schemaVersion: Literal["environment-spaces/v1"]
    drama: ID
    units: Literal["m"]
    nodes: dict[ID, SpaceNode] = Field(min_length=1)
    passages: list[Passage]

    @model_validator(mode="after")
    def hierarchy(self):
        if sum(n.parent is None for n in self.nodes.values())!=1:
            raise ValueError("空间树必须有唯一根节点")
        names=set()
        for key,n in self.nodes.items():
            if (n.parent,n.title) in names:
                raise ValueError(f"{key} 同级空间重名")
            names.add((n.parent,n.title))
            seen=set()
            while key is not None:
                if key not in self.nodes or key in seen:
                    raise ValueError(f"{key} 空间父级缺失或成环")
                seen.add(key)
                key=self.nodes[key].parent
            if n.area and not n.site:
                raise ValueError("区域缺少工程归属")
        return self

    def gaps(self,key,instance):
        node=self.nodes[key]
        state=self.nodes[node.site].states[instance]
        missing=[]
        current=node
        while current.parent:
            if not current.placement:
                missing.append("空间定位待测")
                break
            current=self.nodes[current.parent]
        if not all(ref for _,ref in state.lod):
            missing.append("LOD 分级模型未齐")
        if not state.evidence:
            missing.append("LOD 未核验")
        if node.kind=="房间" and not any(p.evidence and p.kind!="窗" and key in (p.start,p.end) for p in self.passages):
            missing.append("房间通路待核验")
        return missing

    def validate_assets(self, reg):
        import math
        assets={a.id:a for a in reg.assets}
        def pin(link,kind):
            item=assets.get(link.id)
            if not item or item.status=="retired" or item.kind!=kind or (item.sha256,item.version)!=(link.sha256,link.version):
                raise ValueError(f"{link.id} 空间引用失效")
            return item
        sites={b.site for b in reg.buildings.values()}
        areas={(reg.buildings[e.instance].site,e.area):e.areaTitle for e in reg.environments.values()}
        found={}
        for key,n in self.nodes.items():
            if n.site is not None and n.site not in sites:
                raise ValueError(f"{key} 未知工程")
            if n.site and key!=n.site and (not n.parent or self.nodes[n.parent].site!=n.site):
                raise ValueError(f"{key} 不在所属工程下")
            for link in n.modules:
                mod=pin(link,"geometry")
                if (not n.site or mod.subject!=key or not mod.path.endswith(".blend") or
                        any(link not in assets[b.blender.id].sources for b in reg.buildings.values() if b.site==n.site)):
                    raise ValueError(f"{key} 子工程未绑定所有所属实例")
            if n.collections and set(n.collections)!={k for k,b in reg.buildings.items() if b.site==n.site}:
                raise ValueError(f"{key} 集合与实例不一致")
            if n.area:
                pair=(n.site,n.area)
                if pair in found or areas.get(pair)!=n.title:
                    raise ValueError(f"{key} 重复区域或名称不一致")
                found[pair]=key
            expected={k for k,b in reg.buildings.items() if b.site==key}
            if set(n.states)!=expected or (key in sites and key!=n.site):
                raise ValueError(f"{key} 空间实例不完整")
            for k,s in n.states.items():
                if s.project!=reg.buildings[k].blender or s.inherits!=(None if k==key else key):
                    raise ValueError(f"{k} 实例工程或基准继承不一致")
                refs=[f for _,f in s.lod if f]
                if len({f.sha256 for f in refs})!=len(refs):
                    raise ValueError("不同 LOD 不能重复使用同一模型")
                for ref in refs:
                    model=pin(ref,"geometry")
                    if model.subject!=k or (ref!=s.project and s.project not in model.sources):
                        raise ValueError(f"{k} LOD 来源错误")
                if s.evidence and (not refs or any(f not in pin(s.evidence,"plan").sources for f in [s.project,*refs])):
                    raise ValueError("LOD 验收凭证未绑定模型")
        if set(found)!=set(areas) or not sites.issubset(self.nodes):
            raise ValueError("存在未挂接的环境或区域")
        def transform(point,frame):
            x,y,z=point
            a=math.radians(frame.yaw)
            c,s=math.cos(a),math.sin(a)
            return [x*c-y*s+frame.origin[0],x*s+y*c+frame.origin[1],z+frame.origin[2]]
        def world(key,point):
            while self.nodes[key].parent:
                frame=self.nodes[key].placement
                if not frame:
                    raise ValueError(f"{key} 未定位")
                point=transform(point,frame)
                key=self.nodes[key].parent
            return point
        def inside(p,size):
            return all(abs(v)<=d/2+.002 for v,d in zip(p,size))
        for key,node in self.nodes.items():
            f=node.placement
            parent=self.nodes[node.parent].placement if node.parent else None
            if f and parent:
                from itertools import product
                for corner in product(*[(-d/2,d/2) for d in f.size]):
                    if not inside(transform(corner,f),parent.size):
                        raise ValueError(f"{key} 空间越界")
        seen=set()
        for p in self.passages:
            pair=(frozenset([p.start,p.end]),p.kind)
            if pair in seen:
                raise ValueError("重复连接")
            seen.add(pair)
            if p.start==p.end or p.start not in self.nodes or p.end not in self.nodes:
                raise ValueError("连接端点错误")
            if p.evidence:
                proof=pin(p.evidence,"plan")
                sites_used={self.nodes[q].site for q in (p.start,p.end)} - {None}
                for site in sites_used:
                    if any(state.project not in proof.sources for state in self.nodes[site].states.values()):
                        raise ValueError("连接测量未覆盖所涉地点的全部实例")
                if None in (p.width,p.height,p.startPoint,p.endPoint):
                    raise ValueError("连接测量不完整")
                for key,point in [(p.start,p.startPoint),(p.end,p.endPoint)]:
                    frame=self.nodes[key].placement
                    if not frame or not inside(point,frame.size):
                        raise ValueError("连接端点越界")
                if math.dist(world(p.start,p.startPoint),world(p.end,p.endPoint))>.002:
                    raise ValueError("门窗或通道两端不吻合")
        # A doorway reference can inform a reverse angle only across a surveyed door.
        doors = {frozenset((p.start, p.end)) for p in self.passages if p.evidence and p.kind == "门"}
        for img in reg.assets:
            if not img.photo or not img.photo.basis or img.status == "retired":
                continue
            for ref in img.sources:
                other = assets[ref.id].subject
                if other == img.subject:
                    continue
                site = reg.buildings[img.photo.instance].site
                sides = [found[site, reg.environments[c].area] for c in (img.subject, other)]
                if frozenset(sides) not in doors:
                    raise ValueError(f"{img.id} 跨房参考缺少实测相连的门")
        return found


class Registry(Base):
    _spatial: SpatialCatalog | None = PrivateAttr(default=None)
    _space_ids: dict = PrivateAttr(default_factory=dict)
    buildings: dict[ID, Building] = Field(default_factory=dict)
    schemaVersion: AssetStandard
    environments: dict[ID,Environment] = Field(default_factory=dict)
    drama: ID
    packages: list[CharacterPackage | DraftPackage]
    assets: list[Asset] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self):
        table = {a.id: a for a in self.assets}
        if len(table) != len(self.assets):
            raise ValueError("资产编号重复")
        active, resolved, visiting, names, owners = set(), set(), set(), {}, {}

        def resolve(a):
            if a.id in visiting:
                raise ValueError(f"{a.id} 来源循环")
            if a.id in resolved:
                return
            visiting.add(a.id)
            slots = set()
            for link in a.sources:
                src = table.get(link.id)
                if not src or (src.version, src.sha256) != (link.version, link.sha256):
                    raise ValueError(f"{a.id} 来源缺失或已换版 {link.id}")
                if a.status in ("current","source") and src.status in ("candidate", "retired"):
                    raise ValueError(f"{a.id} 引用了候选或停用来源")
                if a.character and src.character and src.subject != a.subject:
                    raise ValueError(f"{a.id} 来源人物不一致")
                if a.character and (src.subject != a.subject or src.variant not in (None,a.variant)):
                    raise ValueError("人物卡来源跨造型或人物")
                slots.add(src.slot)
                resolve(src)
            if a.slot == "card" and not {"portrait","views","expressions"}.issubset(slots):
                raise ValueError(f"{a.id} 缺定妆原照、三视图或表情板")
            visiting.remove(a.id)
            resolved.add(a.id)

        for a in self.assets:
            if not a.path.startswith(f"ai_videos/{self.drama}/"):
                raise ValueError(f"{a.id} 不属于本剧")
            if a.character and names.setdefault(a.subject, a.character) != a.character:
                raise ValueError(f"{a.id} 人物编号与名称冲突")
            if a.status == "current":
                key = a.subject, a.variant, a.slot, a.shot
                if key in active or owners.setdefault(a.sha256, key) != key:
                    raise ValueError(f"{a.id} 当前版本或归属冲突")
                active.add(key)
            resolve(a)
        def pinned(link,kind):
            item = table.get(link.id)
            if (not item or item.kind!=kind or item.version!=link.version or item.sha256!=link.sha256
                    or item.status=="retired"):
                raise ValueError(f"{link.id} 验收资料类型或版本不符")
            return item

        def inspection(item):
            if item.inspection:
                pinned(item.inspection.evidence,"plan")
                if item.inspection.fingerprint!=fingerprint(item):
                    raise ValueError("资产内容已改变，原验收失效")

        # A new lens or a close-up in the same physical room shares the same
        # dressed master. Allow one audited hand-off, never a chain of copies.
        for a in table.values():
            if not a.photo or not a.photo.cameraSource or a.status == "retired":
                continue
            photo, ref = a.photo, a.photo.cameraSource
            src = pinned(ref, "image")
            env, other = self.environments.get(a.subject), self.environments.get(src.subject)
            building = self.buildings.get(photo.instance)
            if (not env or not other or not building or a.category != "背景" or a.kind != "image"
                    or src.category != "背景" or not src.photo or src.status == "retired"
                    or a.subject == src.subject or env.area != other.area
                    or not (env.instance == other.instance == photo.instance == building.site)
                    or not {a.subject, src.subject}.issubset(building.cameras)
                    or env.blender != other.blender or env.layout != other.layout
                    or photo.view != "正向" or photo.stateSource or photo.basis or a.sources != [ref]
                    or src.photo.instance != photo.instance or src.photo.view != "正向"
                    or ref != other.views["正向"] or ref != other.master
                    or src.photo.stateSource or src.photo.cameraSource
                    or (src.photo.basis and (not pinned(src.photo.basis, "image").photo
                        or pinned(src.photo.basis, "image").photo.cameraSource))
                    or src.photo.requestId == photo.requestId or src.sha256 == a.sha256):
                raise ValueError(f"{a.id} 分机位须直接绑定同一空间、同一实例的主机位当前正面定装")
        # A change of set dressing can start from the matching plate of the
        # base instance, never an arbitrary different room or previous revision.
        # Check intermediate edits too, including those no longer in the five views.
        for a in table.values():
            if not a.photo or not a.photo.stateSource or a.status == "retired":
                continue
            photo = a.photo
            ref = photo.stateSource
            src = pinned(ref, "image")
            env = self.environments.get(a.subject)
            instance = self.buildings.get(photo.instance)
            if (not instance or not env or env.instance != instance.site
                    or photo.instance not in env.variants or a.subject not in instance.cameras
                    or env.views.get(photo.view) != ref or not a.sources or a.sources[0] != ref
                    or a.category != "背景" or a.kind != "image" or src.category != "背景"
                    or not src.photo or src.subject != a.subject or src.photo.instance != env.instance
                    or src.photo.view != photo.view or src.photo.stateSource
                    or src.photo.requestId == photo.requestId or src.sha256 == a.sha256
                    or (not photo.basis and (photo.view != "正向" or a.sources != [ref]))):
                raise ValueError(f"{a.id} 变景须逐角度引用同一空间基准实例的当前定装首图")

        # resolve() above has checked all versions and cycles. Validate the entire
        # image lineage, including intermediate takes no longer in the five views.
        for a in table.values():
            if not a.photo or not a.photo.basis or a.status == "retired":
                continue
            basis = a.photo.basis
            base = pinned(basis, "image")
            building = self.buildings.get(a.photo.instance)
            if (not building or a.subject not in building.cameras or a.category != "背景"
                    or a.kind != "image" or base.subject != a.subject or base.category != "背景"
                    or not base.photo or base.photo.instance != a.photo.instance
                    or base.photo.view != "正向" or base.photo.basis
                    or bool(base.photo.stateSource) != bool(a.photo.stateSource)
                    or (base.sources and not base.photo.stateSource and not base.photo.cameraSource)):
                raise ValueError(f"{a.id} 改稿必须回溯到本空间、本实例和本机位的首张正向原图")
            local = False
            for src in (a.sources[1:] if a.photo.stateSource else a.sources):
                r = pinned(src, "image")
                if (r.category != "背景" or not r.photo or r.photo.instance != a.photo.instance
                        or r.photo.requestId == a.photo.requestId or r.sha256 == a.sha256):
                    raise ValueError(f"{a.id} 改稿来源缺原图回执或实例不符")
                if r.subject == a.subject:
                    if bool(a.photo.stateSource) != bool(r.photo.stateSource):
                        raise ValueError(f"{a.id} 变景混入未绑定基准机位的改稿")
                    if not (src == basis or r.photo.basis == basis or
                            (not r.photo.basis and r.sources == [basis] and r.photo.view != '正向')):
                        raise ValueError(f"{a.id} 改稿来源未锚定同一正向原图")
                    local = True
                elif (a.photo.stateSource or a.photo.view != "反向" or r.subject not in building.cameras
                      or r.photo.view != "正向" or r.sources or r.photo.basis):
                    raise ValueError(f"{a.id} 仅反打可借用同实例相邻空间的正向原图")
            if not local:
                raise ValueError(f"{a.id} 缺少本空间的原图参考")

        claimed, paths, states = set(), set(), set()
        projects, area_names, area_ids, photo_ids, photo_hashes = set(), {}, {}, set(), set()
        for key, building in self.buildings.items():
            if building.site not in self.buildings or self.buildings[building.site].site != building.site:
                raise ValueError(f"{key} 缺少完整地点的基准工程")
        for key, building in self.buildings.items():
            project = pinned(building.blender,"geometry")
            layout = pinned(building.layout,"plan")
            if (not project.path.endswith(".blend") or project.subject!=key or layout.subject!=key
                    or building.blender not in layout.sources
                    or (building.site,building.state) in states):
                raise ValueError("工程或布局重复、来源不符或缺少 Blender")
            if project.path.casefold() in paths or project.sha256 in projects:
                raise ValueError("每个实例必须有独立的 Blender 路径和文件摘要")
            projects.add(project.sha256)
            paths.add(project.path.casefold())
            if building.title != self.buildings[building.site].title:
                raise ValueError("同一地点的名称不一致")
            states.add((building.site,building.state))
            if len(set(building.cameras.values())) != len(building.cameras):
                raise ValueError("同一实例机位重名")
            for card in building.cameras:
                env = self.environments.get(card)
                v = env.select(key) if env else None
                if (not v or v.blender!=building.blender or v.layout!=building.layout or
                    v.master not in project.sources or env.instance not in self.buildings or self.buildings[env.instance].site!=building.site):
                    raise ValueError(f"{card} 未绑定同址 Blender、坐标或母图")
                if (area_names.setdefault((building.site,env.area),env.areaTitle)!=env.areaTitle or
                    area_ids.setdefault((building.site,env.areaTitle),env.area)!=env.area):
                    raise ValueError(f"{card} 同址区域编号与名称不唯一")
                claimed.add((card,key))
        for card,env in self.environments.items():
            for v in [env,*env.variants.values()]:
                if card!=v.card or (card,v.instance) not in claimed:
                    raise ValueError(f"{card} 未登记空间实例")
                inspection(v)
                master=pinned(v.master,"image")
                if master.category!="背景":
                    raise ValueError("环境母图必须登记为背景")
                front = v.views.get("正向")
                front_proof = pinned(front, "image").photo if front else None
                basis = (front_proof.basis or front) if front_proof else None
                for name,link in v.views.items():
                    if link is None:
                        continue
                    img=pinned(link,"image")
                    proof=img.photo
                    if (img.category!="背景" or img.subject!=card or not proof or proof.instance!=v.instance
                        or proof.view!=name or proof.width<=proof.height or proof.requestId in photo_ids
                        or img.sha256 in photo_hashes
                        or (proof.basis is not None and proof.basis != basis)
                        or (proof.basis is None and img.sources and not proof.stateSource and not proof.cameraSource
                            and (name=="正向" or img.sources != [basis]))
                        or bool(proof.stateSource) != bool(front_proof and front_proof.stateSource)
                        or (basis != front and proof.basis is None and not img.sources)):
                        raise ValueError(f"{card} {name} 须独立高清 Codex 原图，禁止三维或不明来源衍生图")
                    photo_ids.add(proof.requestId)
                    photo_hashes.add(img.sha256)
                if v.status=="current" and any(table[a.id].status not in ("current","source")
                        for a in (v.master,v.blender,v.layout,*v.views.values())):
                    raise ValueError("正式环境不能使用候选或停用素材")
        keys = set()
        for p in self.packages:
            if p.id in keys or p.id != f"{p.characterId}_{p.version}":
                raise ValueError("角色包编号与版本不一致或重复")
            keys.add(p.id)
            if isinstance(p, DraftPackage):
                for slot in ("portrait", "views", "voice"):
                    link = getattr(p, slot)
                    if link is None:
                        continue
                    item = table.get(link.id)
                    if (not item or item.subject != p.characterId or item.character != p.character
                            or item.slot != slot or item.status == "retired"
                            or (item.version, item.sha256) != (link.version, link.sha256)
                            or (slot != "voice" and item.variant not in (None,p.version))):
                        raise ValueError(f"{p.id} 草稿引用与人物或版本不符")
                continue
            inspection(p)
            card = table.get(p.card.id)
            for slot in ("portrait","views","expressions"):
                link = getattr(p,slot)
                refs = [r for r in card.sources if table[r.id].slot == slot] if card else []
                if refs != [link] or table[link.id].variant not in (None,p.version):
                    raise ValueError(f"{p.id} {slot} 和整卡来源不符")
            if len({p.portrait.sha256,p.views.sha256,p.expressions.sha256,p.card.sha256}) != 4:
                raise ValueError("不同角色素材不能用同一文件代替")
            for slot in ("card", "voice"):
                link = getattr(p, slot)
                a = table.get(link.id)
                if (not a or a.slot != slot or a.character != p.character or a.subject != p.characterId
                        or a.shot or (a.version,a.sha256) != (link.version,link.sha256)
                        or (p.status == "current" and a.status != "current")
                        or (slot == "voice" and a.variant not in (None,p.version))
                        or (slot == "card" and a.variant != p.version)):
                    raise ValueError(f"{p.id} {slot} 人物、版本或状态不符")
        return self


@lru_cache(maxsize=6)
def _photo_log(path, stamp, size):
    events = {}
    for raw in re.findall(r"```json\r?\n(.*?)\r?\n```", path.read_text("utf8"), re.S):
        if "codex_imagegen" not in raw:
            continue
        e = json.loads(raw)
        if e.get("provider") == "codex_imagegen" and e.get("operation") == "image_gen":
            events.setdefault(e["request_id"], {})[e["event"]] = e
    return events


def photo_events(path):
    st = path.stat()
    return _photo_log(path, st.st_mtime_ns, st.st_size)


def check_photo(root, item):
    check_photo_receipt(root/item.path, item.id, item.sha256, item.photo.requestId,
                        item.photo.width, item.photo.height, [r.sha256 for r in item.sources])


def check_photo_receipt(path, label, sha, request_id, width, height, source_hashes):
    """Apply the same file and reference checks to the main plate and film insert proofs."""
    if __package__:
        from .service_request import RequestLog
    else:
        from service_request import RequestLog
    path = path.resolve()
    events = photo_events(RequestLog.resolve(path)).get(request_id, {})
    before, after = events.get("request",{}), events.get("result",{})
    params, result = before.get("request",{}), after.get("response",{})
    evidence = result.get("localArtifact") or events.get("artifact_observed",{}).get("file",{})
    refs = params.get("references",[])
    argv=params.get("argv",[])
    if (not before or not after or result.get("returncode")!=0
            or any(s.startswith("--ref=") for s in argv)
            or before.get("request_fingerprint")!=after.get("request_fingerprint")
            or any(Path(x.get("target",""))!=path for x in (before,after))
            or Path(evidence.get("path",""))!=path or evidence.get("sha256")!=sha
            or [r.get("sha256") for r in refs]!=source_hashes
            or argv.count("--ref")!=len(refs)):
        raise ValueError(f"{label} Codex 原图请求、回执、摘要或参考链不符")
    verify_photo_pixels(path, path.stat(), sha, width, height)


def verify_photo_pixels(path, stat, sha, width, height):
    _check_pixels(path,stat.st_size,stat.st_mtime_ns,stat.st_ino,sha,width,height,stat.st_ctime_ns)


@lru_cache(maxsize=2048)
def _check_pixels(path,size,modified,inode,sha,width,height,created):
    from PIL import Image
    import io
    # A single bounded snapshot keeps the PNG check and the digest on the same bytes.
    if size <= 32 * 1024 * 1024:
        with path.open("rb") as stream:
            raw = stream.read(size + 1)
        actual = hashlib.sha256(raw).hexdigest()
        source = io.BytesIO(raw)
    else:
        actual = digest(path)
        source = path
    if actual != sha:
        raise ValueError(f"{path.name} 原图摘要不符")
    with Image.open(source) as im:
        if im.size != (width,height) or im.format != "PNG" or im.n_frames!=1:
            raise ValueError(f"{path.name} 原图尺寸或格式不符")
        im.verify()


def navigation_registry(owner):
    """Validate ownership and catalog relationships only. Never use for production or acceptance."""
    reg = Registry.model_validate_json((owner / CATALOG).read_bytes())
    if reg.drama != owner.name:
        raise ValueError("资产库归属不符")
    if reg.buildings:
        path=owner/SPACES
        if not path.is_file():
            raise ValueError("缺少环境空间树")
        spatial=SpatialCatalog.model_validate_json(path.read_bytes())
        if spatial.drama!=reg.drama:
            raise ValueError("空间树归属不符")
        reg._space_ids=spatial.validate_assets(reg)
        reg._spatial=spatial
    return reg


def registry(owner):
    reg = navigation_registry(owner)
    if reg.buildings:
        if __package__:
            from .environment_review import inspect_catalog
        else:
            from environment_review import inspect_catalog
        inspect_catalog(owner, reg, fingerprint)
    photos = [asset for asset in reg.assets if asset.photo]
    if photos:
        root = owner.parent.parent.resolve()
        base = (root / "ai_videos" / reg.drama).resolve()
        def verify_photo(item):
            # Registry validation requires every path to start with ai_videos/<drama>/.
            verify_file(root, item, bounds=(root, base))
        if len(photos) < 16:
            for item in photos:
                verify_photo(item)
        else:
            from concurrent.futures import ThreadPoolExecutor
            # Parse the shared request log once before the concurrent reads start.
            verify_photo(photos[0])
            with ThreadPoolExecutor(max_workers=4) as workers:
                list(workers.map(verify_photo, photos[1:]))
    return reg


def load(owner):
    return {a.id:a for a in registry(owner).assets}


def verify_file(root, item, *, bounds=None):
    path = (root / item.path).resolve()
    if bounds is None:
        bounds = root.resolve(), (root / Path(item.path).parts[0] / Path(item.path).parts[1]).resolve()
    resolved_root, base = bounds
    if not base.is_relative_to(resolved_root) or not path.is_relative_to(base) or not path.is_file() or (not item.photo and digest(path) != item.sha256):
        raise ValueError(f"{item.id} 文件丢失、越界或摘要变化")
    if item.photo:
        check_photo_receipt(path, item.id, item.sha256, item.photo.requestId,
                            item.photo.width, item.photo.height, [r.sha256 for r in item.sources])


def check_pointers(root, owner, groups, *, episode):
    """All drama submissions need a scene selection, including silent or empty shots."""
    if (episode is None or episode.parent.resolve() != (owner / "episodes").resolve()
            or not groups or not (episode / "_internal/scene_assets.json").is_file()):
        raise ValueError("缺少本剧逐场环境实例选择，禁止拍摄")
    if any(not g.get("inputs") or not g.get("shots") for g in groups):
        raise ValueError("禁止无环境参考拍摄")
    if __package__:
        from .scene_assets import check_selection
    else:
        import sys
        sys.path.insert(0, str(ROOT))
        from tools.scene_assets import check_selection
    reg = check_selection(episode, groups)
    return _check_references(root, reg, groups)


def _check_references(root, reg, groups):
    refs = [(g, r) for g in groups for r in g["inputs"]]
    table = {a.id:a for a in reg.assets}
    packages = {p.id:p for p in reg.packages if p.status == "current"}
    checked = set()

    def check(item):
        if item.id not in checked:
            verify_file(root, item)
            checked.add(item.id)
            for src in item.sources:
                check(table[src.id])

    for g in groups:
        expected = set()
        selected = {}
        for shot, body in zip(g["shots"],g["promptSpec"]["shots"],strict=True):
            actors = {a["name"] for a in body["actors"]}
            speakers = {a["speaker"] for a in body["dialogue"]}
            picks = shot.get("characterPackages", {})
            if set(picks) != actors | speakers:
                raise ValueError(f"{g['id']} 角色包缺失或多选")
            for name, key in picks.items():
                p = packages.get(key)
                if not p or p.character != name or selected.setdefault(name,key) != key:
                    raise ValueError(f"{name} 角色包无效或同一生成组混用版本")
                check(table[p.voice.id])
                check(table[p.card.id])
                if name in actors:
                    expected.add(p.card.id)
                if name in speakers:
                    expected.add(p.voice.id)
        actual = [r["asset"] for r in g["inputs"] if r.get("character")]
        if set(actual) != expected or len(actual) != len(expected):
            raise ValueError(f"{g['id']} 上传人物卡或声音与选包不符")
    for g,r in refs:
        a = table.get(r.get("asset"))
        if not a or a.status != "current" or any(
            r.get(k) != getattr(a, k) for k in ("path","kind","sha256","slot","character")
        ) or r.get("assetVersion") != a.version:
            raise ValueError(f"{g['id']} {r.get('tag')} 资产未登记、非当前版或归属不一致")
        if a.shot and {s["staging"]["key"] for s in g["shots"]} != {a.shot}:
            raise ValueError(f"{a.id} 被其他镜头引用")
        check(a)
    return True


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("owner", type=Path, nargs="?")
    p.add_argument("--export", action="store_true")
    args = p.parse_args()
    if args.export:
        out = Path(__file__).parent / "schemas/drama-assets.schema.json"
        out.with_name("environment-spaces.schema.json").write_text(json.dumps({
            "$schema":"https://json-schema.org/draft/2020-12/schema",**SpatialCatalog.model_json_schema()
        },ensure_ascii=False,indent=2)+"\n","utf8")
        out.write_text(json.dumps({"$schema":"https://json-schema.org/draft/2020-12/schema",
                                   **Registry.model_json_schema()}, ensure_ascii=False, indent=2)+"\n","utf8")
    if args.owner:
        items = load(args.owner)
        problems = []
        for item in items.values():
            try:
                verify_file(ROOT,item)
            except (ValueError,OSError) as error:
                problems.append(str(error))
        print(f"核验 {len(items)} 项，异常 {len(problems)}")
        if problems:
            raise SystemExit("\n".join(problems))

