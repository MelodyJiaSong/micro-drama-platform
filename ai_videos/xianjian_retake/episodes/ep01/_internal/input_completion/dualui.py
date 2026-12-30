from code import edit,ui
p='projects/ai_video_management/apps/api/routes/video_review__route.py'
edit(p,("        for key, env in reg.environments.items():",'''        for i, package in enumerate(reg.packages):
            result["packages"][i]["missing"] = package.gaps() if hasattr(package,"gaps") else ["缺少人物整包"]
        for key, env in reg.environments.items():'''),('    return dict(**env.model_dump(exclude_none=True), missing=env.gaps(), shots=shots)','''    previews = {}
    if env.comparison:
        pair = env.comparison
        for name, link in (("blender",pair.blenderRender),("unity",pair.unityRender),
                           ("inspection",pair.inspectionView),("master",env.master)):
            item = table[link.id]
            verify_file(review.ROOT,item)
            previews[name] = dict(path=item.path,sha256=item.sha256)
    return dict(**env.model_dump(exclude_none=True), missing=env.gaps(), shots=shots, previews=previews)'''))
c=ui/'components'
edit(c/'ProductionCards.tsx',('import "./ProductionCards.css";','''import "./ProductionCards.css";
import "./EnvironmentReview.css";'''),('type EnvironmentInfo = {','''type EnvironmentInfo = {
  comparison?: { geometry:string;camera:string;unityVersion:string;blenderVersion:string };
  previews: Record<string,{path:string;sha256:string}>;'''),('function EnvironmentStatus({env}', '''function EngineComparison({env}:{env:EnvironmentInfo}) {
  const [mode,choose]=useState("并排");
  const [split,slide]=useState(50);
  const [large,zoom]=useState("blender");
  const modal=useRef<HTMLDialogElement>(null);
  if(!env.comparison || !env.previews?.unity) return null;
  const labels:Record<string,string>={blender:"Blender · Cycles",unity:"Unity · Standard",master:"环境母图",inspection:"斜侧面 · 检查模型边界"};
  const src=(key:string)=>mediaUrl(env.previews[key].path)+"&v="+env.previews[key].sha256;
  function tile(key:string) {
    return <button className="er-tile" onClick={()=>{zoom(key);modal.current?.showModal();}}>
      <img src={src(key)} alt={labels[key]}/><b>{labels[key]}</b></button>;
  }
  return <section className="engine-review" aria-label="双引擎审看">
    <header><h2>同机位对比</h2><div>{["并排","滑动对照","空间检查"].map(m=>
      <button key={m} aria-pressed={mode===m} onClick={()=>choose(m)}>{m}</button>)}</div></header>
    {mode==="滑动对照"?<>
      <div className="er-slide">
        <img src={src("unity")} alt="Unity"/>
        <img style={{clipPath:"inset(0 "+(100-split)+"% 0 0)"}} src={src("blender")} alt="Blender"/>
        <i style={{left:split+"%"}}/>
        <input type="range" min="0" max="100" aria-label="拖动分界线" value={split} onChange={e=>slide(+e.target.value)}/>
      </div><div className="er-caption"><b>Blender</b><span>拖动对照</span><b>Unity</b></div></>:
      <div className="er-pair">{mode==="并排"?<>{tile("blender")}{tile("unity")}</>:<>{tile("master")}{tile("inspection")}</>}</div>}
    <p>共用母图、网格与相机 · {env.comparison.geometry} · Blender {env.comparison.blenderVersion} / Unity {env.comparison.unityVersion}</p>
    <dialog ref={modal} className="er-zoom" onClick={e=>{if(e.target===modal.current)modal.current.close();}}>
      <header><strong>{labels[large]}</strong><button onClick={()=>modal.current?.close()}>关闭</button></header>
      <img alt={labels[large]} src={src(large)}/>
      <footer>{Object.entries(labels).map(([key,title])=><button key={key} aria-pressed={large===key} onClick={()=>zoom(key)}>{title}</button>)}</footer>
    </dialog>
  </section>;
}

function EnvironmentStatus({env}'''),('    <strong>环境资产 · 母图','    <strong>环境资产 · 母图'),('      {env ? <>\n        <h2>关联镜头', '      {env ? <>\n        <EngineComparison env={env}/>\n        <h2>关联镜头'))
(c/'EnvironmentReview.css').write_text('''.engine-review{border:1px solid var(--border);border-radius:14px;padding:16px;margin:12px 0 20px;min-width:0;background:var(--bg-panel);color:var(--text)}
.engine-review header,.er-caption,.er-zoom footer{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px;margin:6px 0 12px}
.engine-review button{border:1px solid var(--border);border-radius:8px;color:inherit;background:transparent;padding:7px 12px;cursor:pointer;font:inherit}
.engine-review button[aria-pressed=true]{color:var(--accent-strong);background:var(--bg-active)}
.er-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.engine-review .er-tile{padding:0;overflow:hidden;cursor:zoom-in;min-width:0}
.engine-review .er-tile b{display:block;margin:7px}
.engine-review .er-pair img,.engine-review .er-slide img{width:100%;height:auto;aspect-ratio:16/9;display:block;max-height:none;object-fit:contain}
.er-slide{position:relative;overflow:hidden;border-radius:9px}
.er-slide img+img,.er-slide input{position:absolute;inset:0}
.er-slide i{position:absolute;top:0;bottom:0;width:2px;background:white;box-shadow:0 0 6px #000}
.er-slide input{opacity:0;width:100%;height:100%;cursor:ew-resize;margin:0}
.er-slide:focus-within{outline:2px solid var(--accent-strong)}
.er-zoom{background:#11191f;color:#f6f9fa;width:94vw;max-width:94vw;border:0;border-radius:12px}
.er-zoom::backdrop{background:#070e15ce}
.engine-review .er-zoom img{display:block;width:100%;height:73vh;object-fit:contain}
@media(max-width:800px){.er-pair{grid-template-columns:1fr}.er-zoom footer{font-size:12px}}
''','utf8')
edit(c/'AssetLibrary.tsx',('type Pack = {','type Pack = { missing?:string[];'),('type Library = {','type Library = { environments?:Record<string,{deck:string;card:string;title:string;status:string;missing:string[]}>;'),('  const choices=data.assets.filter','''  const homes=Object.values(data.environments??{});
  const choices=data.assets.filter'''),('    <div className="asset-layout">','''    {category==="背景" && homes.length>0 && <details open={!q.get("subject")}><summary>全部环境主页 · {homes.length} 处 · 点击审看 Blender 与 Unity</summary>
      <div className="asset-grid">{homes.map(h=><a key={h.card} href={"/drama?"+new URLSearchParams({drama:"ai_videos/"+drama,deck:h.deck,id:h.card})}>
        {h.title} · {h.status==="current"&&!h.missing.length?"完成":"待验收"} ↗</a>)}</div></details>}
    <div className="asset-layout">'''),('        {pack ? <><p>', '''        {pack && <p><strong>人物包验收 · {pack.status==="current"&&pack.missing?.length===0?"完成":"待验收"}</strong>　{pack.missing?.join("、")}</p>}
        {pack ? <><p>'''))

