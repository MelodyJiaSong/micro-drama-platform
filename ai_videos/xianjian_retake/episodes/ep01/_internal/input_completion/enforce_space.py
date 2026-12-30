from pathlib import Path
def replace(p,items):
 f=Path(p);s=f.read_text('utf8')
 for pair in items:
  a,*rest=pair
  assert a in s,a
  if len(rest)==1:s=s.replace(a,rest[0],1)
  else:
   end,repl=rest;i=s.index(a);j=s.index(end,i+len(a));s=s[:i]+repl+s[j:]
 f.write_text(s,encoding='utf8')
replace('tools/asset_registry.py',[
 ('class EnginePair(Base):','def fingerprint(item):',''),
 ('class Environment(Base):\n    comparison: EnginePair | None = None','''class SpaceState(Base):
    instance: ID
    layout: Link'''),
 ('    blender: Link | None','    blender: Link'),
 ('        if not self.comparison:', '        if not self.inspection',''),
 ('        if self.comparison:', '        return self\n\n\nclass Asset','''        if not self.materials or not self.anchors or len(self.views)!=5:
            raise ValueError(f"{self.card} 环境包缺少 " + "、".join(self.gaps()))
        if self.status=="current" and self.gaps():
            raise ValueError("环境实例未校准或验收已失效")
        return self


class Environment(SpaceState):
    variants: dict[ID, SpaceState] = Field(default_factory=dict)

    def select(self, key):
        return self if self.instance==key else self.variants.get(key)

    @model_validator(mode="after")
    def versions(self):
        for key, state in self.variants.items():
            if key==self.instance or key!=state.instance or state.card!=self.card or state.deck!=self.deck:
                raise ValueError("环境变体归属错误")
        if len({s.blender.sha256 for s in [self,*self.variants.values()]})!=1+len(self.variants):
            raise ValueError("不同空间状态不得复用同一工程")
'''),
 ('class BuildingView(Base):','class Registry(Base):','''class Building(Base):
    """An immutable physical state. Multiple states can belong to the same site."""
    site: ID
    state: Label
    title: Label
    blender: Link
    layout: Link
    cameras: dict[ID, ID] = Field(min_length=1)


'''),
 ('        assigned, paths = set(), set()', '        keys = set()\n        for p in self.packages:', '''        claimed, paths, states = set(), set(), set()
        for key, building in self.buildings.items():
            project = pinned(building.blender,"geometry")
            layout = pinned(building.layout,"plan")
            if (not project.path.endswith(".blend") or project.subject!=key or layout.subject!=key
                    or building.blender not in layout.sources or project.sha256 in paths
                    or (building.site,building.state) in states):
                raise ValueError("工程或布局重复、来源不符或缺少 Blender")
            paths.add(project.sha256)
            states.add((building.site,building.state))
            if len(set(building.cameras.values())) != len(building.cameras):
                raise ValueError("同一实例机位重名")
            for card in building.cameras:
                env = self.environments.get(card)
                v = env.select(key) if env else None
                if (not v or v.blender!=building.blender or v.layout!=building.layout or
                    v.master not in project.sources or self.buildings[env.instance].site!=building.site):
                    raise ValueError(f"{card} 未绑定同址 Blender、坐标或母图")
                claimed.add((card,key))
        for card,env in self.environments.items():
            for v in [env,*env.variants.values()]:
                if card!=v.card or (card,v.instance) not in claimed:
                    raise ValueError(f"{card} 未登记空间实例")
                inspection(v)
                master=pinned(v.master,"image")
                if master.category!="背景":
                    raise ValueError("环境母图必须登记为背景")
                for name,link in v.views.items():
                    img=pinned(link,"image")
                    if (img.category!="背景" or img.subject!=card or v.blender not in img.sources
                        or v.layout not in img.sources or v.master not in img.sources):
                        raise ValueError(f"{card} {name} 空间图缺少同版母图、坐标或工程")
                if v.status=="current" and any(table[a.id].status not in ("current","source")
                        for a in (v.master,v.blender,v.layout,*v.views.values())):
                    raise ValueError("正式环境不能使用候选或停用素材")
'''),
 ('    refs = [(g,r) for g in groups for r in g["inputs"]]','''    if owner.name=="xianjian_retake" or (owner/"_internal/asset_registry.json").is_file() and registry(owner).environments:
        if not episode or not (episode/"_internal/scene_assets.json").is_file() or not groups:
            raise ValueError("缺少逐场环境实例选择，禁止拍摄")
        mandatory=True
        if any(not g.get("inputs") or not g.get("shots") for g in groups):
            raise ValueError("禁止无环境参考拍摄")
    refs = [(g,r) for g in groups for r in g["inputs"]]''')])
replace('tools/scene_assets.py',[
 ('class EnvironmentUse(Base):',"import re\nfrom typing import Annotated\nfrom pydantic import StringConstraints\n\n# Actual camera coordinates in metres, using Blender's Z-up convention.\nVector3 = Annotated[list[float],Field(min_length=3,max_length=3)]\nclass StageBinding(Base):\n    instance: ID\n    blender: Link\n\n\nclass Camera(Base):\n    name: ID\n    eye: Vector3\n    target: Vector3\n    lensMm: float = Field(gt=0,allow_inf_nan=False)\n    sensorMm: float = Field(gt=0,allow_inf_nan=False)\n\n    @model_validator(mode=\"after\")\n    def direction(self):\n        import math\n        if self.eye==self.target or not all(map(math.isfinite,self.eye+self.target)):\n            raise ValueError(\"无效机位\")\n        return self\n\n\nclass Marker(Base):\n    subject: Label\n    color: Annotated[str,StringConstraints(pattern=\"^#[a-fA-F0-9]{6}$\")]\n    shape: Label\n    position: Vector3\n    facing: float = Field(ge=0,lt=360)\n\n\nclass PlateReceipt(Base):\n    shot: ID\n    instance: ID\n    camera: Camera\n    master: Link\n    blender: Link\n    projection: Link\n    provider: Label\n    requestId: Label\n    outputSha256: SHA\n    review: Literal[\"写实与空间已复核\"]\n    reviewer: Label\n\n\nclass ShotSpace(Base):\n    camera: Camera\n    projection: Link\n    generation: Link\n    blocking: Link\n    overhead: Link\n    markers: list[Marker] = Field(min_length=1)\n    firstFrame: Link | None = None\n    unityMotion: Link | None = None\n    unityRecord: Link | None = None\n\n    @model_validator(mode=\"after\")\n    def markers_unique(self):\n        if (len({m.subject for m in self.markers})!=len(self.markers) or\n                len({(m.color.lower(),m.shape) for m in self.markers})!=len(self.markers)):\n            raise ValueError(\"人物和关键物须有唯一的颜色形状标识\")\n        return self\n\n\nclass MotionRecord(Base):\n    engine: Literal[\"Unity\"]\n    shot: ID\n    instance: ID\n    blender: Link\n    camera: Camera\n    outputSha256: SHA\n    scene: Label\n    durationMs: int = Field(gt=0)\n\n\ndef action_type(text):\n    if re.search(\"武打|搏斗|交手|格挡|挥剑|劈砍|刺向|刀剑|对剑|打斗|出拳|踢击|迎战|交锋|挥刀|拔剑|斩击|砍向|打飞|剑气|御剑|出剑|挥鞭|攻向|厮杀|反击|追杀|持剑|打伤|中剑|击退|受击|打戏\",text):\n        return \"武打\"\n    if re.search(\"追逐|翻滚|翻身跃|翻越|纵身|旋身|腾空|坠落|跌落|冲刺|疾跑|飞跃|飞扑|跳下|跃下|掠过|施法|追赶|闪避|躲闪|撞倒|撞飞|爆炸|摔倒|飞身|追打|起跳|水上飘|复杂动作\",text):\n        return \"复杂动作\"\n    return \"普通\"\n\n\n"+'class EnvironmentUse(Base):\n    production: ShotSpace | None = None'),
 ('Literal["直接","裁切","换机位","待核对"]','Literal["直接","裁切","换机位","待核对","写实生成"]'),
 ('class Selection(Base):','''class Selection(Base):
    productionKey: ID | None = None
    actionType: Literal["普通","复杂动作","武打"] | None = None'''),
 ('class SceneAssets(Base):','''class SceneAssets(Base):
    stage: StageBinding | None = None'''),
 ('        counts = {}','''        counts = {}
        backgrounds = set()
        if self.drama=="xianjian_retake" and not self.assetStandard:
            raise ValueError("禁止移除环境前置标准")'''),
 ('            if self.assetStandard and any(','''            if self.assetStandard:
                if not scene.stage:
                    raise ValueError(f"{key} 未绑定场次 Blender 实例")
                for shot in scene.shots:
                    if not shot.actionType or shot.productionKey!=key+"_"+shot.id:
                        raise ValueError(f"{key} 缺分级或镜头归属不符")
                    if shot.environment and shot.environment.production:
                        if shot.environment.plate.sha256 in backgrounds:
                            raise ValueError("写实背景须逐镜独立生成")
                        backgrounds.add(shot.environment.plate.sha256)
            if self.assetStandard and any('''),
 ('    checked = set()\n    for group in groups:','''    checked = set()
    reg=registry(episode.parent.parent) if doc.assetStandard else None
    reports={}
    internal=set()
    if reg:
        for home in reg.environments.values():
            for env in [home,*home.variants.values()]:
                internal.update(a.sha256 for a in (env.master,*env.views.values()))
        internal.update(s.environment.production.projection.sha256 for scene in doc.scenes.values()
                        for s in scene.shots if s.environment and s.environment.production)
    for group in groups:
        required=set()
        if reg and any(r.get("sha256") in internal for r in group["inputs"]):
            raise ValueError("母图、空间校核图、三维投影禁止直传")
'''),
 ('            selected.update((ref.id', '''            if reg:
                if sid not in reports:
                    reports[sid]=environment_report(episode.parents[3],episode,reg,scene)
                info=reports[sid].get(st)
                if not info or info["reason"]:
                    raise ValueError(f"{sid}_{st} "+(info["reason"] if info else "缺环境实例"))
                use=pick.environment
                proof=use.production
                if action_type(json.dumps(body,ensure_ascii=False))!="普通" and not proof.unityMotion:
                    raise ValueError("动作描述要求 Unity 预演")
                for link in (use.plate,proof.overhead,proof.blocking,proof.firstFrame,proof.unityMotion):
                    if link:
                        if link not in pick.references:
                            raise ValueError("空间输入不在逐镜选包中")
                        required.add(link.id)
                if not any(ref.get("asset")==proof.blocking.id and ref.get("tag")==body.get("positionReference")
                           for ref in group["inputs"]):
                    raise ValueError("提示词未指向同机位几何图")
            selected.update((ref.id'''),
 ('        for ref in group.get("inputs", []):','''        if reg:
            actual=[r.get("asset") for r in group["inputs"] if r.get("slot") in ("plate","overhead","blocking","firstFrame","motion")]
            if set(actual)!=required or len(actual)!=len(required):
                raise ValueError("实际上传的环境、首帧或动作参考与逐镜绑定不符")
        for ref in group.get("inputs", []):'''),
 ('def validate_dual_files','def environment_report',"def production_issues(root,scene,shot,env,table,resolve,extra=\"\"):\n    \"\"\"Same fail-closed gate for historical review and actual upload.\"\"\"\n    failed={}\n    use=shot.environment\n    if (not scene.stage or not env or env.instance!=scene.stage.instance\n            or env.blender!=scene.stage.blender or env.status!=\"current\" or env.gaps()):\n        failed[\"场次实例与 Blender\"]=\"跨场地须拆场或重新选实例\" if not env else \"实例未校准、版本不符或未验收\"\n    p=use.production if use else None\n    complex_motion=shot.actionType in (\"武打\",\"复杂动作\") or action_type(shot.title+extra)!=\"普通\"\n    if not shot.actionType:\n        failed[\"动作分级与 Unity 预演\"]=\"未登记动作分级\"\n    if complex_motion and not (p and p.unityMotion and p.unityRecord):\n        failed[\"动作分级与 Unity 预演\"]=\"武打或复杂动作缺同实例 Unity MP4 及导出记录\"\n    if not p or not env or not use:\n        failed[\"本镜写实背景与来源\"]=\"缺少写实生成凭证，禁止用母图、裁切或三维渲染代替\"\n        failed[\"俯视与带景几何标识\"]=\"缺少同机位带景几何与俯视绑定\"\n        return failed\n    def require(test,reason):\n        if not test:raise ValueError(reason)\n    def image(link,slot=None):\n        a=resolve(link)\n        require(a.kind==\"image\" and (not slot or a.slot==slot), \"参考类型不符\")\n        return a\n    try:\n        plate=image(use.plate,\"plate\")\n        source=image(p.projection)\n        require(env.blender in source.sources and env.layout in source.sources,\"机位投影未绑定布局和工程\")\n        require(use.method==\"写实生成\" and use.source==env.master and use.review and\n                all(a in plate.sources for a in (env.master,p.projection,p.generation)),\"写实来源或四项外观审核缺失\")\n        rec=resolve(p.generation)\n        require(rec.kind==\"plan\" and rec.path.endswith(\".json\"),\"无生成记录\")\n        r=PlateReceipt.model_validate_json((root/rec.path).read_bytes())\n        require((r.instance,r.camera,r.blender,r.master,r.projection,r.outputSha256)==\n                (env.instance,p.camera,env.blender,env.master,p.projection,use.plate.sha256)\n                and r.shot==shot.productionKey,\"写实生成记录与镜头版本不符\")\n        require(not re.search(\"blender|unity|workbench|cycles\",r.provider,re.I),\"原始三维渲染不得直传\")\n        require(plate.sha256 not in {a.sha256 for a in (env.master,p.projection,*env.views.values())},\"原始图不得直传\")\n        from PIL import Image\n        with Image.open(root/plate.path) as im:\n            require(max(im.size)>=1280 and min(im.size)>=720,\"背景不足 720p\")\n            im.verify()\n        if p.firstFrame:\n            frame=image(p.firstFrame,\"firstFrame\")\n            require(use.plate in frame.sources and frame.sha256!=plate.sha256,\"首帧缺少本镜写实背景来源\")\n    except (ValueError,KeyError,OSError) as ex:\n        failed[\"本镜写实背景与来源\"]=str(ex).splitlines()[0]\n    try:\n        geom=image(p.blocking,\"blocking\")\n        overhead=image(p.overhead,\"overhead\")\n        require(use.plate in geom.sources and p.projection in geom.sources and env.layout in overhead.sources,\n                \"几何图须叠加于本镜背景并使用同一机位，俯视须来自同版布局\")\n        require({m.subject for m in p.markers}.issuperset(shot.characterPackages),\"缺人物标识\")\n        require(len({x.sha256 for x in (p.blocking,p.overhead,use.plate,p.projection)})==4,\"空间参考重复\")\n        require(any(m.subject in env.anchors for m in p.markers),\"未标识环境关键物\")\n    except (ValueError,KeyError,OSError) as ex:\n        failed[\"俯视与带景几何标识\"]=str(ex).splitlines()[0]\n    if p.unityMotion or p.unityRecord:\n        try:\n            require(p.unityMotion and p.unityRecord,\"动作预演与导出凭证须成对\")\n            video=resolve(p.unityMotion)\n            log=resolve(p.unityRecord)\n            require(video.kind==\"video\" and video.slot==\"motion\" and video.path.lower().endswith(\".mp4\")\n                    and env.blender in video.sources and p.unityRecord in video.sources and log.kind==\"plan\",\n                    \"Unity 预演未绑定同版 Blender 和导出凭证\")\n            data=MotionRecord.model_validate_json((root/log.path).read_bytes())\n            require((data.instance,data.camera,data.blender,data.shot,data.outputSha256)==\n                    (env.instance,p.camera,env.blender,shot.productionKey,video.sha256),\"Unity 动作预演归属错误\")\n        except (ValueError,KeyError,OSError) as ex:\n            failed[\"动作分级与 Unity 预演\"]=str(ex).splitlines()[0]\n    return failed\n\n\n"),
 ('        env = reg.environments[use.home]\n        issues = []','''        home_env = reg.environments[use.home]
        selected=home_env.select(scene.stage.instance) if scene.stage else None
        env=selected or home_env
        issues = []
        failures=production_issues(root,scene,shot,selected,assets,resolve)
        if failures:
            issues.extend(failures.values())'''),
 ('            if env.blender:\n                resolve(env.blender)','            if env.inspection:', '''            resolve(env.blender)
            resolve(env.layout)
'''),
 ('            method=use.method,version=env.master.version,','''            instance=scene.stage.instance if scene.stage else None, actionType=shot.actionType, checks=failures,
            method=use.method,version=env.master.version,'''),
 ('if not home or home["images"][0]["path"] != master.path or use.master != env.master:', 'if not home or (env is home_env and home["images"][0]["path"] != master.path) or use.master != env.master:'),
 ('        result[shot.id] = dict','''        if issues and "场次实例与 Blender" not in failures and any(i not in failures.values() for i in issues):
            failures["场次实例与 Blender"]="；".join(issues)
        result[shot.id] = dict''')])
replace('tools/seedance_audit.py',[
 ('    for row in view.get("shots", []):\n        cast_missing', '''    spatial=("场次实例与 Blender","本镜写实背景与来源","俯视与带景几何标识","动作分级与 Unity 预演")
    counts=Counter()
    for row in view.get("shots", []):
        cast_missing'''),
 ('        reason = info["reason"] if info else failure','''        for label in spatial:
            detail=info.get("checks",{}).get(label,"") if info else failure
            counts[label]+=bool(detail)
            row["validation"].append(dict(label=label,status="failed" if detail else "passed",reason=detail))
        reason = info["reason"] if info else failure'''),
 ('    if reason or cast_gaps:', '''    for label in spatial:
        n=counts[label]
        view["validation"].append(dict(label=label,status="failed" if n or not view.get("shots") else "passed",
             reason=f"{n} 镜未通过" if n else "" if view.get("shots") else failure))
    if reason or cast_gaps:''')])
ui=Path('projects/ai_video_management/apps/ui/src/components')
replace(ui.parents[2]/'api/routes/video_review__route.py',[
 ('    previews = {}\n    projects = {}','    return dict(**env.model_dump', '''    previews = {}
    projects = {}
    for state in [env,*env.variants.values()]:
        building=reg.buildings[state.instance]
        def payload(link):
            item=table[link.id]
            verify_file(review.ROOT,item)
            return dict(path=item.path,sha256=item.sha256)
        projects[state.instance]=dict(title=building.title,state=building.state,
            camera=building.cameras[card],blender=payload(state.blender),
            views={name:payload(link) for name,link in {"写实来源 · 待核对":state.master,**state.views}.items()},
            limitations=state.limitations,anchors=state.anchors,materials=state.materials)
''')])
replace(ui/'ProductionCards.tsx',[
 ('type StageView =','  previews: Record<string', '''type SpaceFile={path:string;sha256:string};
type StageProject={title:string;state:string;camera:string;blender:SpaceFile;views:Record<string,SpaceFile>;limitations:string;anchors:string[];materials:string[]};
type EnvironmentInfo = {
  card:string;
  instance:string;
  projects:Record<string,StageProject>;
'''),
 ('function EngineComparison','function EnvironmentStatus', '''function SpaceReview({env}:{env:EnvironmentInfo}){
  const [key,select]=useState(env.instance);
  const [large,zoom]=useState("");
  const dialog=useRef<HTMLDialogElement>(null);
  const project=env.projects?.[key];
  if(!project)return null;
  const src=(file:SpaceFile)=>"/api/media?"+new URLSearchParams({path:file.path,v:file.sha256});
  return <section className="engine-review" aria-label="环境实例">
    <header><h2>{project.title} · {project.state}</h2>
      {Object.entries(env.projects).map(([id,s])=><button key={id} aria-pressed={id===key} onClick={()=>{select(id);zoom("")}}>{s.state}</button>)}
      <a href={src(project.blender)} download={key+".blend"}>下载 Blender 工程</a>
    </header>
    <p>实例 {key} · 机位 {project.camera}　{project.limitations}</p>
    <p>空间校核图仅供制作使用。俯视图上北下南，部分视图隐藏遮挡物。送拍前须逐镜生成写实空镜和带景几何图。</p>
    <div className="er-views">{Object.entries(project.views).map(([name,file])=>
      <button className="er-tile" key={name} onClick={()=>{zoom(name);dialog.current?.showModal()}}>
        <img src={src(file)} alt={name}/><b>{name}</b></button>)}</div>
    <dialog className="er-zoom" ref={dialog} onClick={e=>{if(e.target===dialog.current)dialog.current.close()}}>
      <header>{env.card} · {large}<button onClick={()=>dialog.current?.close()}>关闭</button></header>
      {project.views[large] && <img src={src(project.views[large])} alt={large}/>}
      <footer>{Object.keys(project.views).map(n=><button key={n} onClick={()=>zoom(n)} aria-pressed={n===large}>{n}</button>)}</footer>
    </dialog>
  </section>
}

'''),
 ('    {env?.projects?.key &&','    {book.groups.some(g=>g.kind==="characters"', '''    {env?.instance && <SpaceReview key={env.card} env={env}/>}
''')])
replace(ui/'AssetLibrary.tsx',[
 ('comparison?:{blenderRender:{id:string};unityRender:{id:string}};', 'instance:string;views:Record<string,{id:string}>;master:{id:string};'),
 ('{homes.filter(h=>h.comparison).length} 组双引擎对比','{new Set(homes.map(h=>h.instance)).size} 套 Blender 实例'),
 ('点击审看 Blender 与 Unity','点击审看 Blender 工程与五向空间图'),
 ('{h.comparison && <div>{[h.comparison.blenderRender,h.comparison.unityRender]', '{h.views && <div>{[h.master,h.views["广角空间总览"]]'),
 ('i===0?"Blender":"Unity"','i===0?"母图":"空间校核"')])
with (ui/'EnvironmentReview.css').open('a',encoding='utf8') as f:f.write("""
.er-views{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:12px}
.er-views .er-tile img{object-fit:contain;aspect-ratio:16/9;width:100%}
.engine-review header a{color:inherit;text-decoration:underline}
""")

