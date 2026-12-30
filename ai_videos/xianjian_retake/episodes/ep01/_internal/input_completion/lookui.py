from code import edit,ui
edit('tools/asset_registry.py',('class Building(Base):','''class BuildingView(Base):
    before: Link
    blender: Link
    unity: Link


class Building(Base):
    renders: dict[ID, BuildingView] = Field(default_factory=dict)'''),('            assigned.add(card)\n                masters.append(env.master)','''            assigned.add(card)
                masters.append(env.master)
            for card, view in building.renders.items():
                if card not in building.cameras or len({view.before.sha256,view.blender.sha256,view.unity.sha256}) != 3:
                    raise ValueError("建筑试拍机位或照片错误")
                for link, project in ((view.before,None),(view.blender,building.blender),(view.unity,building.unity)):
                    img = pinned(link,"image")
                    if img.subject != card or self.environments[card].master not in img.sources or (project and project not in img.sources):
                        raise ValueError("试拍照片必须绑定当前机位母图和对应工程")'''))
edit(ui.parents[1]/'api/routes/video_review__route.py',('        projects.update(title=building.title, camera=building.cameras[card],','''        projects["views"] = []
        for view_id, pair in building.renders.items():
            view = reg.environments[view_id]
            files = {}
            for name, link in (("master",view.master),("before",pair.before),("blender",pair.blender),("unity",pair.unity)):
                item = table[link.id]
                verify_file(review.ROOT,item)
                files[name] = dict(path=item.path,sha256=item.sha256)
            projects["views"].append(dict(id=view_id,title=view.title,files=files))
        projects.update(title=building.title, camera=building.cameras[card],'''))
edit(ui/'components/ProductionCards.tsx',('type EnvironmentInfo = {','''type StageView = {id:string;title:string;files:Record<string,{path:string;sha256:string}>};
function StageGallery({views,card}:{views:StageView[];card:string}) {
  const [id,pick]=useState(card);
  const [left,compare]=useState("before");
  const [large,zoom]=useState("blender");
  const dialog=useRef<HTMLDialogElement>(null);
  const view=views.find(v=>v.id===id)??views[0];
  if(!view)return null;
  const names:Record<string,string>={master:"原始参考",before:"上一版粗模",blender:"Blender · Cycles",unity:"Unity · 实时渲染"};
  const src=(k:string)=>"/api/media?"+new URLSearchParams({path:view.files[k].path,v:view.files[k].sha256});
  return <>
    <header><div>{views.map(v=><button key={v.id} aria-pressed={v.id===view.id} onClick={()=>pick(v.id)}>{v.title}</button>)}</div>
    <select aria-label="左侧对照" value={left} onChange={e=>compare(e.target.value)}>{["before","master","unity"].map(k=><option key={k} value={k}>{names[k]}</option>)}</select></header>
    <div className="er-pair">{[left,"blender"].map(k=><button className="er-tile" key={k} onClick={()=>{zoom(k);dialog.current?.showModal()}}>
      <img alt={view.title+" · "+names[k]} src={src(k)}/><b>{names[k]}</b></button>)}</div>
    <dialog className="er-zoom" ref={dialog} onClick={e=>{if(e.target===dialog.current)dialog.current.close()}}>
      <header>{view.title} · {names[large]}<button onClick={()=>dialog.current?.close()}>关闭</button></header>
      <img alt={names[large]} src={src(large)}/><footer>{Object.entries(names).map(([k,n])=><button key={k} onClick={()=>zoom(k)} aria-pressed={large===k}>{n}</button>)}</footer>
    </dialog>
  </>;
}

type EnvironmentInfo = {'''),('projects?:{title?:','projects?:{views?:StageView[];title?:'),('Unity 解压后用 Hub 打开，再打开 {env.projects.scene}','Unity 解压后用 Hub 打开，从「看景」打开建筑预览。场景文件为 {env.projects.scene}'),('      <p>空间粗模 · 房间连接和外壳含推定部分，材质与光照待验收。</p>','''      {!!env.projects.views?.length && <StageGallery key={env.card} views={env.projects.views} card={env.card}/>}
      <p>建筑试拍 · 部分构图有调整。房间连接与外壳含推定部分，材质与光照待验收。</p>'''))

