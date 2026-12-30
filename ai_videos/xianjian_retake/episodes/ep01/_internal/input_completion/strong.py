from code import edit
edit('tools/asset_registry.py',('class Asset(Link):','''class CharacterPackage(Package):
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


class Environment(Base):
    deck: ID
    card: ID
    title: Label
    master: Link
    views: dict[Literal["正向","反向","侧向","广角空间总览","俯视布局"],Link]
    materials: list[Label]
    anchors: list[Label]
    blender: Link | None
    simulation: Literal["待建","粗模","已校准","受限"]
    limitations: Label
    status: Literal["pending","current","retired"]

    def gaps(self):
        missing = [v for v in ("正向","反向","侧向","广角空间总览","俯视布局") if v not in self.views]
        if not self.materials:
            missing.append("材质")
        if not self.anchors:
            missing.append("固定陈设")
        if self.simulation == "待建":
            missing.append("仿真评估")
        return missing

    @model_validator(mode="after")
    def complete(self):
        if (self.simulation in ("粗模","已校准")) != bool(self.blender):
            raise ValueError("仿真状态和工程不一致")
        if len(set(v.sha256 for v in self.views.values())) != len(self.views):
            raise ValueError("不同机位不得重复使用同一张图")
        if self.status == "current" and self.gaps():
            raise ValueError(f"{self.card} 环境包缺少 " + "、".join(self.gaps()))
        return self


class Asset(Link):'''),('    schemaVersion: Literal["drama-assets/v1"]','    schemaVersion: Literal["drama-assets/v1","drama-assets/v2"]\n    environments: dict[ID,Environment] = Field(default_factory=dict)'),('packages: list[Package | DraftPackage]', 'packages: list[CharacterPackage | Package | DraftPackage]'),('        keys = set()\n        for p in self.packages:', '''        homes = set()
        for key, env in self.environments.items():
            if key != env.card or env.card in homes:
                raise ValueError("环境主页和资产编号不一致")
            homes.add(env.card)
            links = [env.master, *env.views.values()]
            if env.blender:
                links.append(env.blender)
            for link in links:
                a = table.get(link.id)
                if not a or (link.version,link.sha256) != (a.version,a.sha256):
                    raise ValueError(f"{key} 环境资产已变更")
                if link == env.blender:
                    if a.kind != "geometry" or not a.path.endswith(".blend"):
                        raise ValueError("仿真必须登记 Blender 工程")
                elif a.kind != "image" or a.category != "背景":
                    raise ValueError("环境图必须登记为背景")
                if env.status == "current" and a.status not in ("source","current"):
                    raise ValueError("正式环境不能使用候选或停用素材")
        keys = set()
        for p in self.packages:'''),('            for slot in ("card", "voice"):', '''            if self.schemaVersion == "drama-assets/v2" and not isinstance(p,CharacterPackage):
                raise ValueError(f"{p.id} 缺少定妆照、三视图或表情图指针")
            if isinstance(p,CharacterPackage):
                card = table.get(p.card.id)
                for slot in ("portrait","views","expressions"):
                    link = getattr(p,slot)
                    refs = [r for r in card.sources if table[r.id].slot == slot] if card else []
                    if refs != [link] or table[link.id].variant not in (None,p.version):
                        raise ValueError(f"{p.id} {slot} 和整卡来源不符")
                if len({p.portrait.sha256,p.views.sha256,p.expressions.sha256,p.card.sha256}) != 4:
                    raise ValueError("不同角色素材不能用同一文件代替")
            for slot in ("card", "voice"):'''),('or (slot == "card" and a.variant != p.version)', 'or (slot == "voice" and a.variant not in (None,p.version))\n                        or (slot == "card" and a.variant != p.version)'))
edit('tools/scene_assets.py',('class Selection(Base):','''class EnvironmentUse(Base):
    home: ID
    master: Link
    plate: Link
    method: Literal["直接","裁切","换机位","待核对"]
    source: Link | None
    framing: list[list[float]] | None = None
    review: dict[Literal["材质","建筑","陈设","光线"],Label] | None = None

    @model_validator(mode="after")
    def proof(self):
        if self.method == "裁切" and (not self.framing or len(self.framing)!=2 or
                any(len(pair)!=2 for pair in self.framing) or
                any(b<=a for a,b in zip(*self.framing))):
            raise ValueError("缺少裁切范围")
        if self.review is not None and len(self.review)!=4:
            raise ValueError("换机位必须逐项复核材质、建筑、陈设、光线")
        return self


class Selection(Base):
    environment: EnvironmentUse | None = None'''),('    numbering: Literal','    assetStandard: Literal["drama-assets/v2"] | None = None\n    numbering: Literal'),('            if self.numbering:', '''            if self.assetStandard and any(not s.environment or s.environment.plate not in s.references for s in scene.shots):
                raise ValueError(f"{key} 每镜必须绑定环境主页和本镜背景")
            if self.numbering:'''))

