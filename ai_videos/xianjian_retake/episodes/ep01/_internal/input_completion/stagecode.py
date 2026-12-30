from code import edit,ui
edit('tools/asset_registry.py',('TYPES = {','TYPES = {"archive": {".zip"}, '),('"geometry", "plan"]','"geometry", "plan", "archive"]'),
('class Registry(Base):','''class Building(Base):
    title: Label
    blender: Link
    unity: Link
    cameras: dict[ID, ID] = Field(min_length=1)
    overview: Link


class Registry(Base):
    buildings: dict[ID, Building] = Field(default_factory=dict)'''),
('        homes = set()', '''        assigned, paths = set(), set()
        for key, building in self.buildings.items():
            if len(set(building.cameras.values())) != len(building.cameras):
                raise ValueError("同栋建筑的机位名重复")
            masters = []
            for card in building.cameras:
                env = self.environments.get(card)
                if not env or card in assigned or env.blender != building.blender or env.comparison:
                    raise ValueError("房间或机位必须唯一指向整栋共享工程")
                assigned.add(card)
                masters.append(env.master)
            for link, kind, ext in ((building.blender,"geometry",".blend"),
                                    (building.unity,"archive",".zip"),(building.overview,"image",".png")):
                asset = pinned(link,kind)
                if (asset.subject != key or asset.path in paths or not asset.path.endswith(ext)
                        or any(m not in asset.sources for m in masters)):
                    raise ValueError("建筑工程重复或来源不完整")
                paths.add(asset.path)
        homes = set()'''),
('            homes.add(env.card)','''            homes.add(env.card)
            if self.drama == "xianjian_retake" and (env.comparison or (env.blender and key not in assigned)):
                raise ValueError("请通过建筑登记共享工程，禁止按机位登记独立模型")'''))
edit('tools/scene_assets.py',('            if env.blender:\n                resolve(env.blender)','''            if env.blender:
                resolve(env.blender)
                for building in reg.buildings.values():
                    if env.card in building.cameras:
                        resolve(building.unity)
                        resolve(building.overview)'''))
edit(ui.parents[1]/'api/routes/video_review__route.py',('    projects = {}','''    projects = {}
    for key, building in reg.buildings.items():
        if card not in building.cameras:
            continue
        for name in ("blender", "unity", "overview"):
            item = table[getattr(building, name).id]
            verify_file(review.ROOT, item)
            projects[name] = dict(path=item.path, sha256=item.sha256)
        projects.update(title=building.title, camera=building.cameras[card],
                        scene=f"Assets/{key}/{key}.unity", key=key)
        break'''))
edit(ui/'components/ProductionCards.tsx',('projects?:{blender:', 'projects?:{title?:string;camera?:string;key?:string;overview?:{path:string;sha256:string};blender:'),('    {env?.comparison && <EngineComparison env={env}/>}','''    {env?.projects?.key && <section className="engine-review" aria-label="建筑共享工程">
      <header><h2>{env.projects.title} · 整栋工程</h2><strong>当前机位 · {env.projects.camera}</strong></header>
      <div className="er-projects">
        {(["blender","unity"] as const).map(key=>{
          const file=env.projects![key];
          return <a key={key} download={env.projects!.key+(key==="unity"?".zip":".blend")}
            href={"/api/media?path="+encodeURIComponent(file.path)+"&v="+file.sha256}>
            {key==="unity"?"下载 Unity 工程 · ZIP":"下载 Blender 工程 · .blend"}</a>;
        })}
        <small>Blender 时间轴切换机位。Unity 解压后用 Hub 打开，再打开 {env.projects.scene}</small>
      </div>
      <p>空间粗模 · 房间连接和外壳含推定部分，材质与光照待验收。</p>
    </section>}
    {env?.comparison && <EngineComparison env={env}/>}'''))
p=ui/'components/ProductionCards.tsx'
s=p.read_text('utf8').replace('    if(!id) return;\n    const abort=new AbortController();\n    fetch("/api/environment-home?', '    setEnv(undefined);\n    if(!id) return;\n    const abort=new AbortController();\n    fetch("/api/environment-home?')
p.write_text(s,encoding='utf8')
p=__import__('pathlib').Path('ai_videos/xianjian_retake/README.md')
s=p.read_text('utf8');start=s.index('**环境对比怎么读**');end=s.index('**验收证据**',start)
p.write_text((s[:start]+'''**建筑工程**　同一建筑只保存一份 Blender 工程和一个 Unity 场景。房间、角度和镜头通过建筑登记表引用机位，共享墙体、开口、陈设与尺度。水月宫与余杭客栈可从各房间的环境主页打开。场地照片和母图保留用于核对；推定连接、造像与材质按粗模管理，校准和双引擎验收前不能标完成。

'''+s[end:]).replace('全环境双引擎对照','环境与建筑工程'),encoding='utf8')
