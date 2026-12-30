import { SpacePanel } from "./PublicSpacePanel";
import { below, cameraOwner, matchingSpaces, shotUrl, spacePose, type SpaceNode, spaceUrl } from "../lib/publicSpaces";
import { useEffect, useRef, useState } from "react";
import type { ModelViewerElement } from "@google/model-viewer";
import { Link, useSearchParams } from "react-router-dom";
import { useFileChanges } from "../lib/fileEvents";
import { downloadLayout, discTime, loadPublicAssets, modelView, proofHref, proofId, validRender, PUBLIC_INDEX, publicFileUrl, searchEnvironments,
  guideSections, headingAnchor, PUBLIC_SECTIONS, sectionHref, PUBLIC_ASSETS_PATH, type PublicSection, type Environment, type Model, type PublicCatalog, type Survey, type View } from "../lib/publicAssets";
import { ZoomableImage } from "./ZoomableImage";
import PublicAssetBook, {chapterAnchor, DocumentButton} from "./PublicAssetBook";
import "./PublicAssetsPage.css";

type ScoutProps = { focusNode?:SpaceNode; allowDownload:boolean; model: Model; name: string; layout: Survey; angle: string; mode: string; choose: (key:string)=>void };

function Scout({ focusNode, allowDownload, model, name, layout, angle, mode, choose }: ScoutProps) {
  const show=mode!=="";
  const overview=!!focusNode || mode==="overview" || mode==="cut";
  const cut=mode==="cut";
  const focus=focusNode && spacePose(focusNode.placement,cut);
  const card=useRef<HTMLElement>(null);
  const viewer = useRef<ModelViewerElement>(null);
  const spec=layout.structure;
  const interiors=spec?.rooms.filter(r=>r.kind==="indoor")??[];
  const box = interiors.length ? [
    Math.min(...interiors.map(r=>r.bounds[0])),Math.min(...interiors.map(r=>r.bounds[1])),
    Math.max(...interiors.map(r=>r.bounds[3])),Math.max(...interiors.map(r=>r.bounds[4])),
  ] : layout.bounds;
  const [x0,y0,x1,y1] = cut ? box : layout.bounds;
  const centre=(y0+y1)/2;
  const level = cut && interiors.length ? Math.min(...interiors.map(r=>r.bounds[2]))+.6 : layout.path[0][2]+1.3;
  const overall = `${(x0+x1)/2}m ${level}m ${-centre}m`;
  const range = Math.max((x1-x0)*(cut?1.57:1.22),(y1-y0)*(cut?2.15:1.22),10);
  const orbit = cut ? `-8deg 15deg ${range}m` : `-19deg 56deg ${range}m`;
  // Change the attribute spellings on repeated clicks. This resets a dragged camera without
  // unloading the GLB, dropping the material state or losing keyboard focus.
  const [reset, setReset] = useState(false);
  const jump=(next:string)=>{
    if(next===mode)setReset(r=>!r);
    else choose(next);
  };
  const [failed, setFailed] = useState(false);
  const file = model.preview;
  const url = publicFileUrl(file.file, file.sha256);
  const a = model.access;
  const cam = layout.cameras.find(c=>c.id===angle) ?? layout.cameras[0];
  const view = modelView(cam);
  const hidden=overview ? undefined : cam.hideLayers;
  const suffix=reset?" ":"";
  const target=(overview?(focus?.target??overall):view.target)+suffix;
  const camera=(overview?(focus?.orbit??orbit):view.orbit)+suffix;
  const fov=(overview?"32deg":view.field)+suffix;
  useEffect(()=>{
    if(!show)return;
    const id=requestAnimationFrame(()=>card.current?.scrollIntoView?.({block:"start"}));
    return ()=>cancelAnimationFrame(id);
  },[show,mode]);
  useEffect(() => {
    if (show) void import("@google/model-viewer").catch(() => setFailed(true));
  }, [show]);
  useEffect(()=>{
    const el=viewer.current;
    if (!show || !el) return;
    let active=true;
    const apply=async()=>{
      await el.updateComplete;
      if(!active || !el.loaded)return;
      if(spec)for (const material of el.model?.materials??[]) {
        if (!material.name.startsWith("CUT_")) continue;
        const pbr=material.pbrMetallicRoughness;
        const [r,g,b]=pbr.baseColorFactor;
        const layer=material.name.match(/^CUT_LAYER(\d+)_/);
        const hide=cut || (layer && hidden?.includes(Number(layer[1])));
        material.setAlphaMode(hide ? "BLEND" : "OPAQUE");
        pbr.setBaseColorFactor([r,g,b,hide?0:1]);
      }
      el.jumpCameraToGoal();
    };
    const ready=()=>{void apply().catch(()=>{if(active)setFailed(true);});};
    el.addEventListener("load",ready);
    if (el.loaded) ready();
    return ()=>{active=false;el.removeEventListener("load",ready);};
  },[show,cut,hidden,spec,camera,target,fov,file.sha256]);
  return <section className="pa-scout" ref={card} data-scout={mode}>
    <div className="pa-row">
      <h3>{focusNode?"基础模型 · "+focusNode.title:"三维勘景"}</h3>
      <button type="button" aria-expanded={show} onClick={() => {setFailed(false);jump(show?"":"overview");}}>
        {show ? "收起模型" : focusNode ? "在模型中定位" : "查看三维模型"}　{(file.bytes/1048576).toFixed(1)} MB
      </button>
    </div>
    {show && (failed ? <p role="alert">暂时无法显示三维模型，仍可下载 GLB 或 Blender 工程。</p>
      : <>
        <div className="pa-tabs">
          <button type="button" aria-pressed={overview&&!cut} onClick={()=>jump("overview")}>{focusNode?"回到此处":"总览"}</button>
          {!!interiors.length && <button type="button" aria-pressed={cut} onClick={()=>jump(cut?"overview":"cut")}>{cut?"合上屋顶":"揭开屋顶"}</button>}
          {!focusNode&&layout.cameras.map(c=><button type="button" key={c.id} aria-label={c.label+"勘景"} aria-pressed={!overview && c===cam}
            onClick={()=>jump(c.id)}>{c.label}</button>)}
        </div>
        <model-viewer data-framed={!overview?"true":"false"} ref={viewer} key={file.sha256} camera-controls touch-action="pan-y" src={url} alt={name+"勘景模型"}
          onError={()=>setFailed(true)} loading="eager" interaction-prompt="none" interpolation-decay="90"
          camera-orbit={camera} camera-target={target}
          field-of-view={fov} min-camera-orbit="auto 0deg 0.08m" max-camera-orbit={focus?.maxOrbit??"auto 180deg 850m"}
          min-field-of-view="5deg" max-field-of-view="100deg" shadow-intensity={cut?"0":"0.35"} exposure="1.05">
          {focus&&<span key={focus.target} aria-hidden="true" slot="hotspot-center" className="pa-map-pin" data-position={focus.target}/>}
        </model-viewer>
        {focusNode&&<p className="pa-fine">圆点标示「{focusNode.title}」的集合中心。可旋转、缩放或揭顶查看周围结构。模型显示正常状态，改造对照见状态图。</p>}
        {cut && <p className="pa-fine">已隐藏 {spec?.cutaway.join("、")}。下载工程保留全部构件。</p>}
        {!overview && <p className="pa-fine">从 {cam.label}机位观察　·　{cam.lens} mm　·　再次点击机位可复位</p>}
      </>)}
    {!focusNode&&<>
    <p>沿 {a.length_m} m 路线检测了 {a.n} 个位置。数字通行测试宽 {a.test_width_m} m、高 {a.test_height_m} m，相邻采样点最大落差 {(a.highest_step_m*100).toFixed(1)} cm。</p>
    {show && hidden?.length && <p className="pa-fine">此机位临时隐藏{hidden.map(i=>spec?.cutaway[i]?.split(" · ")[0]).join("、")}，其余屋面保留。切回总览可还原。</p>}
    <p className="pa-fine">模型用于核对空间与走位。机位初始画幅与实渲一致。拖动可旋转，滚轮可缩放。网页预览简化了材质和灯光。{allowDownload&&<a href={url} download={file.file}>下载 GLB ↓</a>}</p>
    <details><summary>模型与视线检查</summary>
      {model.checks && <><p>{model.checks.connected} 个区域已连通，含 {model.materials} 种材质。门洞与转身仅核对当前静态布置。</p>
        <ul>{model.checks.openings.map(o=><li key={o.name}>{o.name}　·　{o.rays} 条净空测线</li>)}
          {model.checks.turns.map(t=><li key={t.name}>{t.name}　·　转身直径 {t.diameter_m} m</li>)}
          {model.checks.branches.map(p=><li key={p.name}>{p.name}　·　{p.length_m} m，检查 {p.n} 处</li>)}</ul></>}
      <ul>{model.visibility.map(item=><li key={item.label}>{item.label}　·　{item.visible?"可见":"受遮挡"}</li>)}</ul>
      <code>{model.objects} 个对象　·　Blender SHA-256　{model.sha256}</code>
    </details>
    </>}
  </section>;
}

function LocalScout({item,node}:{item:Environment;node:SpaceNode}) {
  const [mode,choose]=useState("");
  if(!item.blender || !item.layout)return null;
  return <Scout focusNode={node} allowDownload={false} model={item.blender} name={node.title}
    layout={item.layout} angle="" mode={mode} choose={choose}/>;
}

function Plan({ layout, model, angle, choose, coordinates, allowDownload }: {allowDownload:boolean; layout: Survey; model?: Model; coordinates?:Environment["coordinates"]; angle: string; choose: (angle:string)=>void }) {
  const cam = layout.cameras.find(c=>c.id===angle) ?? layout.cameras[0];
  const [u,v,w,h]=layout.bounds;
  const x0=Math.min(u,cam.eye[0]), x1=Math.max(w,cam.eye[0]);
  const y0=Math.min(v,cam.eye[1]), y1=Math.max(h,cam.eye[1]);
  const factor = Math.min(494/(x1-x0),302/(y1-y0));
  const x = (n:number) => 272+(n-(x1+x0)/2)*factor;
  const y = (n:number) => 176-(n-(y1+y0)/2)*factor;
  const ruler=factor<1?50:factor<3?20:factor<7?10:3;
  const sight = model?.cameras.find(c=>c.id===cam.id);
  const savePlan = () => downloadLayout(layout,model);
  return <section className="pa-plan">
    <h3>空间与机位</h3>
    <p>{layout.origin}　东为 +X，北为 +Y，向上为 +Z，单位为米。</p>
    <div className="pa-plan-grid">
      <svg viewBox="0 0 544 352" role="img" aria-label="勘景平面图，虚线为通行路线，实线为当前机位朝向">
        <defs><marker id="pa-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10Z" fill="#a43215"/></marker></defs>
        {layout.zones.map(z => <rect key={z.name} x={x(z.area[0])} y={y(z.area[3])}
          width={(z.area[2]-z.area[0])*factor} height={(z.area[3]-z.area[1])*factor} className={"pa-"+z.fill}><title>{z.name}</title></rect>)}
        {layout.footprints?.map((shape,i)=>{
          const points=shape.points.map(p=>x(p[0])+","+y(p[1])).join(" ");
          const colour=({"tree":"#628779","roof":"#d2b28e","deck":"#bf9050","quarry":"#abaeab","void":"#869190",
            "ramp":"#fff5d3","water":"#abd6e1","ridge":"#b0ae9d","wall":"#b0a38c","stonework":"#8e8379",
            "land":"#d7e3c8","road":"#efe6d3","floor":"#e8d2ac"} as Record<string,string>)[shape.fill]??"#e1d6be";
          return shape.width ? <polyline key={i} points={points} fill="none" stroke={colour} strokeWidth={Math.max(shape.width*factor,1)}/>
            :<polygon key={i} points={points} fill={colour} stroke="#918674" strokeWidth=".5"/>;
        })}
        {layout.structure?.branches.map(b=><polyline key={b.name} fill="none" stroke="#23644d" strokeDasharray="4 3" strokeWidth={2} points={b.path.map(p=>x(p[0])+","+y(p[1])).join(" ")}><title>{b.name}</title></polyline>)}
        {layout.structure?.stations.map(p=><circle key={p.name} cx={x(p.xyz[0])} cy={y(p.xyz[1])} r={p.radius*factor} fill="#b5eee1" stroke="#217168"><title>{p.name}</title></circle>)}
        <polyline fill="none" stroke="#23644d" strokeDasharray="6 4" strokeWidth={2.5} points={layout.path.map(p => x(p[0])+","+y(p[1])).join(" ")}/>
        {layout.zones.filter(z => (z.area[2]-z.area[0])*factor > 14*z.name.length+6 && (z.area[3]-z.area[1])*factor>17).map(z =>
          <text key={z.name} x={x(z.area[0])+5} y={y(z.area[3])+14}>{z.name}</text>)}
        <line x1={x(cam.eye[0])} y1={y(cam.eye[1])} x2={x(cam.target[0])} y2={y(cam.target[1])} stroke="#a43215" strokeWidth={2.5} markerEnd="url(#pa-arrow)"/>
        <circle cx={x(cam.eye[0])} cy={y(cam.eye[1])} r="7" fill="#ac391c" stroke="white" strokeWidth={2}/>
        <text x="514" y="24">↑ 北</text>
        <path d={"M20 324v6h"+factor*ruler+"v-6"} fill="none" stroke="#264039" strokeWidth="2"/>
        <text x="20" y="319">{ruler} m</text>
      </svg>
      <div>
        <div className="pa-tabs">{layout.cameras.map(c => <button key={c.id} type="button" aria-label={c.label+"机位"} aria-pressed={c===cam} onClick={()=>choose(c.id)}>{c.label}</button>)}</div>
        <p>机位 {cam.id}　·　{cam.lens} mm</p>
        <p>坐标 ({cam.eye.join(", ")})<br/>朝向 ({cam.target.join(", ")})</p>
        <p className="pa-fine">红点为机位，红线指向取景中心，绿虚线标出通行路线，青圈为转身位置。俯拍时机位与目标可重叠。</p>
        {sight && !sight.aim_clear && <p className="pa-fine">此构图的中心视线先经过「{sight.first_hit}」。</p>}
        {allowDownload&&(coordinates?<DocumentButton doc={coordinates} label="下载布景坐标"/>:<button type="button" onClick={savePlan}>下载布景坐标 ↓</button>)}
      </div>
    </div>
    <details><summary>地标和接景位置</summary>
      <ul>{layout.ports.map(p=><li key={p.name}>{p.name} ({p.xyz.join(", ")})　{p.note}</li>)}</ul>
      <ul>{layout.anchors.map(p=><li key={p.name}>{p.name} ({p.xyz.join(", ")})</li>)}</ul>
    </details>
  </section>;
}

function ViewPreview({view,alt=""}:{view:View;alt?:string}) {
  const [failed,fail]=useState("");
  const preview=view.thumbnail;
  const file=preview && preview.sha256!==failed ? preview : view;
  return <img src={publicFileUrl(file.file,file.sha256)} alt={alt} decoding="async" loading="lazy"
    onError={file===preview?()=>fail(file.sha256):undefined}/>;
}

function Gallery({ item, angle, choose }: { item: Environment; angle: string; choose: (angle:string)=>void }) {
  const view = item.views.find(v => v.key===angle) ?? item.views[0];
  const image = (v: View) => publicFileUrl(v.file,v.sha256);
  const [missing,fail] = useState("");
  return <section className="pa-gallery">
    {missing===view.file ? <p role="alert">当前原图未找到，请刷新目录或核对本机文件。</p>
      : <ZoomableImage src={image(view)} alt={item.name+" · "+view.title} className="pa-main-photo" onError={()=>fail(view.file)}/>}
    {item.views.length===1 && item.spaces?<h3 className="pa-shot-heading">{view.title}</h3>:<div className="pa-strip">{item.views.map(v => <button type="button" key={v.key} aria-pressed={view===v} onClick={()=>{choose(v.key);fail("");}}>
      <ViewPreview view={v}/>{v.title}
    </button>)}</div>}
    {angle!==view.key && <p className="pa-fine">此机位暂无选定图，当前展示正向参考。</p>}
    <p>{view.note}</p>
    <div className="pa-row">
      {item.renders?.some(r=>r.kind==="lighting"&&r.key===view.key)&&
        <Link to={proofHref(item.id,"lighting."+view.key)}>对照这个机位的 Blender 实渲 ↗</Link>}
      {item.blender&&item.layout?.cameras.some(c=>c.id===view.key)&&
        <Link to={shotUrl(item,view.key,"scout")}
          onClick={()=>document.querySelector(".pa-scout")?.scrollIntoView?.({block:"start"})}>在这个机位勘景 ↗</Link>}
    </div>
    <div className="pa-row"><span className="pa-fine">原创设计图　{view.width} × {view.height}</span><a href={image(view)} download={view.file}>下载当前原图 ↓</a></div>
    <details><summary>原图凭据</summary><code>请求　{view.request}<br/>SHA-256　{view.sha256}</code></details>
  </section>;
}

function Proof({item,code}:{item:Environment;code:string}) {
  const renders=item.renders?.filter(r=>validRender(item,r))??[];
  const selected=renders.find(r=>proofId(r)===code);
  const file=code==="plan"?item.plan?.preview:selected;
  const photo=selected?.kind==="lighting"?item.views.find(v=>v.key===selected.key):null;
  const cam=item.layout?.cameras.find(c=>c.id===photo?.key);
  const title=code==="plan"?"平面与通路":selected?.title||photo?.title;
  if(!file)return <p role="alert">这张校核图尚未登记。<Link to={"?id="+item.id}>返回场地</Link></p>;
  const plates=renders.filter(r=>r.kind==="plates");
  const checks=renders.filter(r=>r.kind==="lighting");
  return <article className="pa-detail pa-proof">
    <div className="pa-row">
      <Link to={photo?shotUrl(item,photo.key):item.spaces?spaceUrl(item.spaces,item.spaces.instance):"?id="+item.id}>← {item.name}</Link>
      <Link to={"?book=1#"+chapterAnchor(item.id,item.name)}>在图册中查看</Link>
    </div>
    <p className="pa-caption">{item.layout?.structure?.instance}　/　v{item.version}　/　{photo?"机位对照":"工程图纸"}</p>
    <h1>{item.name} · {title}</h1>
    <div className="pa-tabs" aria-label="工程图纸">
      {item.plan?.preview&&<Link aria-current={code==="plan"?"page":undefined} to={proofHref(item.id,"plan")}>平面与通路</Link>}
      {plates.map(r=><Link key={r.key} aria-current={r===selected?"page":undefined} to={proofHref(item.id,proofId(r))}>{r.key==="open"?"整场揭顶":r.title}</Link>)}
    </div>
    {photo?<p>{photo.note}　{cam&&<span className="pa-fine">{cam.lens} mm　·　相机坐标（米） {cam.eye.join("，")}</span>}</p>
      :<p>{selected?.key==="open"?"隐藏可拆屋顶后从高处查看，同一场地的室内外边界和陈设都保留在原位。":item.route}</p>}
    <div className="pa-comparison">
      {photo&&<figure><figcaption>AI 写实设计图　<a download={photo.file} href={publicFileUrl(photo.file,photo.sha256)}>下载原图</a></figcaption>
        <ZoomableImage src={publicFileUrl(photo.file,photo.sha256)} alt={item.name+" · "+title+"设计图"} className="pa-proof-image"/></figure>}
      <figure><figcaption>{code==="plan"?"米制平面图":"Blender 实际渲染"}　<a download={file.file} href={publicFileUrl(file.file,file.sha256)}>下载查看</a></figcaption>
        <ZoomableImage src={publicFileUrl(file.file,file.sha256)} alt={item.name+" · "+title+"校核图"} className="pa-proof-image"/></figure>
    </div>
    {photo&&<p className="pa-fine">两图用于对照同一方向的构图。设计图保留材质与氛围，门窗位置、光路和遮挡按右侧或下方的模型图核对。</p>}
    {checks.length>0&&<><h2>换机位对照</h2>
      <div className="pa-tabs">{checks.map(r=><Link key={r.key} aria-current={r===selected?"page":undefined} to={proofHref(item.id,proofId(r))}>
        {item.views.find(v=>v.key===r.key)?.title??r.key}</Link>)}</div></>}
  </article>;
}

function Detail({ data, item }: { data: PublicCatalog; item: Environment }) {
  const [copied,setCopied]=useState("");
  const [params,setParams]=useSearchParams();
  const spec=item.layout?.structure;
  const scouting=params.get("scout")??"";
  const mode=item.blender && item.layout && (scouting==="overview" || (scouting==="cut" && spec?.cutaway.length)
    || item.layout.cameras.some(c=>c.id===scouting)) ? scouting : "";
  const requested=mode || params.get("view");
  const spaces=item.spaces;
  const selectedSpace=params.get("space")||params.get("room");
  const selectedState=params.get("state")||undefined;
  const instance=params.get("instance");
  const owner=spaces && requested && cameraOwner(spaces,requested);
  const focus=spaces?(selectedSpace||owner||instance||spaces.site):"";
  const local=spaces && focus!==spaces.site && focus!==spaces.instance;
  const atInstance=!!spec && instance===spec.instance && !selectedSpace && !requested && !selectedState;
  const downloads=atInstance||!spec;
  if (spaces && (!Object.hasOwn(spaces.nodes,focus) || (instance && instance!==spaces.instance) ||
      (owner && selectedSpace && selectedSpace!==owner) ||
      (selectedState && (!Object.hasOwn(spaces.nodes[focus].states,selectedState) ||
        Object.keys(spaces.nodes[focus].states).length===1)) || (requested&&!owner&&!["overview","cut"].includes(requested))))
    return <p role="alert">这个空间、实例、机位或状态没有对应登记。<Link to={"?id="+item.id}>返回场地</Link></p>;
  const cameras=spaces && local?new Set(below(spaces,focus).flatMap(k=>spaces.nodes[k].cameras)):null;
  const photos=cameras?item.views.filter(v=>cameras.has(v.key)):item.views;
  const seed=photos.length && local?photos[0].key:spec?.rooms.find(r=>r.key===params.get("room"))?.views[0];
  const angle=item.layout?.cameras.find(v=>v.id===requested)?.id??item.views.find(v=>v.key===requested)?.key??seed??"front";
  const choose=(k:string,scout=false)=>{
    if(spaces&&k){
      const next=new URLSearchParams(shotUrl(item,k,scout?"scout":"view").split("?")[1]);
      setParams(next,{replace:!!mode===!!scout});
      return;
    }
    const next=new URLSearchParams(params);
    for(const key of ["view","scout","room","space","state","instance"])next.delete(key);
    if(k)next.set(scout?"scout":"view",k);
    setParams(next,{replace:!!mode===!!scout});
  };
  const active=spec?.rooms.find(r=>r.views.includes(angle));
  const copy = async () => {
    try { await navigator.clipboard.writeText(item.prompt);setCopied("已复制"); }
    catch { setCopied("请选择下方文字复制"); }
  };
  const localGallery=local && (!selectedState||selectedState==="normal") && photos.length>0 &&
    <Gallery item={{...item,views:photos}} angle={angle} choose={choose}/>;
  const panel=spaces&&<SpacePanel item={item} graph={spaces} focus={focus} state={selectedState} gallery={localGallery}/>;
  if(spaces && (local || selectedState) && !mode) return <article className="pa-detail pa-local">
    {panel}
    {local&&<LocalScout item={item} node={spaces.nodes[focus]}/>}
  </article>;
  const instanceLink="?id="+item.id+"&instance="+spec?.instance;
  return <article className="pa-detail">
    <div className="pa-row"><div className="pa-caption">{spec?.instance??item.id}　/　{item.type}　/　v{item.version}</div>
      {item.blender&&item.layout&&<Link to={shotUrl(item,"overview","scout")}
        onClick={()=>{if(mode==="overview")document.querySelector(".pa-scout")?.scrollIntoView?.({block:"start"});}}>三维勘景 ↗</Link>}
      {spec&&data.handbook&&<Link to={"?book=1#"+chapterAnchor(item.id,item.name)}>在图册与指南.md 中查看 ↗</Link>}
    </div>
    <div className="pa-row"><h1>{item.name}</h1>
      {spec && !atInstance && <Link to={instanceLink}>进入实例与工程 →</Link>}
      {atInstance && item.archive && <a className="pa-bundle" download={item.archive.file}
        href={publicFileUrl(item.archive.file,item.archive.sha256)}>下载整套资产 ↓　{(item.archive.bytes/1048576).toFixed(1)} MB</a>}
    </div>
    {atInstance && item.assembly && <section className="pa-assembly">
      <h3>分层 Blender 总装</h3>
      <p>解压整套资产，打开 <code>instances/{spec?.instance}/{item.assembly.file}</code>。基础模型保留在包内原位，移动项目时一起移动整个场地目录。</p>
      <p>{Object.keys(item.spaces!.nodes).length-2} 个子空间　·　{Object.keys(item.spaces!.scenes).length} 个场景状态　·　共用 {item.blender?.objects.toLocaleString("zh-CN")} 个基础物件</p>
      {item.spaceIndex&&<DocumentButton doc={item.spaceIndex} label="空间与状态登记"/>}
    </section>}
    <p className="pa-lead">{item.summary}</p>
    {!mode&&panel}
    {spec && !spaces && <div className="pa-spaces">
      <div className="pa-tabs" aria-label="场地分区">{spec.rooms.map(r=>
        <button key={r.key} type="button" aria-pressed={r===active} onClick={()=>choose(r.views[0])}>{r.name}　{r.views.length} 张</button>)}</div>
      <p>{active?.features}</p>
    </div>}
    <div className="pa-detail-grid">
      <Gallery item={item} angle={angle} choose={choose}/>
      <section className="pa-info">
        <h3>布景设计</h3>
        <p>{item.intent}</p>
        <dl>
          <dt>状态</dt><dd>{item.state}</dd>
          <dt>尺度</dt><dd>{item.scale}</dd>
          <dt>材质</dt><dd>{item.look}</dd>
          <dt>动线</dt><dd>{item.route}</dd>
          {!spaces&&item.layout?.districts&&<><dt>分区</dt><dd>{item.layout.districts.map(d=><div key={d.name} className="pa-district">
            <strong>{d.name}</strong>{"　"}{d.rooms.map(r=><Link key={r} to={"?id="+item.id+"&room="+r}>
              {spec?.rooms.find(v=>v.key===r)?.name}</Link>)}
          </div>)}</dd></>}
          <dt>光线</dt><dd>{item.light}</dd>
        </dl>
        <h3>换机位要保留</h3>
        <ul>{item.anchors.map(s=><li key={s}>{s}</li>)}</ul>
        {downloads && item.blender && <a className="pa-save" href={publicFileUrl(item.blender.file,item.blender.sha256)} download={item.blender.file}>{item.assembly?"下载 Blender 基础模型 ↓":"下载 Blender 工程 ↓"}</a>}
      </section>
    </div>
    {spec && <section><h3>室内外怎么连</h3>
      {spec.links.map(t=><div className="pa-door" key={t.name}>
        <strong>{spec.rooms.find(r=>r.key===t.fromRoom)?.name} ↔ {spec.rooms.find(r=>r.key===t.toRoom)?.name}</strong>
        <span>{t.name}　{t.width} × {t.height} m</span>
      </div>)}
      <p className="pa-fine">{spec.notes.join(" ")}</p>
      {item.plan&&<details><summary>平面与人体尺度</summary><ZoomableImage
        alt={item.name+" · 静态通行与开口"} src={item.plan.preview?publicFileUrl(item.plan.preview.file,item.plan.preview.sha256):"data:image/svg+xml;base64,"+item.plan.svg} className="pa-book-plan"/></details>}
      <p className="pa-fine">{item.reviewLabel??"模型、通行、机位及图组已完成技术检查，独立审查待完成。"}</p>
      {atInstance && item.archive&&<details><summary>整包内容和校验值</summary>
        <p>包含 Blender、GLB、米制坐标、{item.views.length} 张高清参考原图、逐图提示词、场地 Markdown、门洞校核图和文件校验表。影片研究帧仅留在本机。</p>
        {item.plan?.vector&&<DocumentButton doc={item.plan.vector} label="下载矢量平面图 SVG"/>}
        {item.archive.manifest&&<DocumentButton doc={item.archive.manifest} label="文件校验表"/>}
        <code>SHA-256　{item.archive.sha256}</code></details>}
    </section>}
    <div className="pa-caution"><strong>{spec?"连续性说明":"研究备选 · 尚未入库"}</strong>　{item.limits}</div>
    {item.plan?.preview&&<div className="pa-tabs">
      <Link to={proofHref(item.id,"plan")}>平面与通路</Link>
      {item.renders?.filter(r=>r.kind==="plates").map(r=>
        <Link key={r.key} to={proofHref(item.id,proofId(r))}>{r.key==="open"?"整场揭顶":r.title}</Link>)}
    </div>}
    {item.layout && (downloads||mode) && <Plan allowDownload={downloads} coordinates={item.coordinates} layout={item.layout} model={item.blender} angle={angle} choose={choose}/>}
    {item.blender && item.layout && (downloads||mode) && <Scout allowDownload={downloads} model={item.blender} name={item.name} layout={item.layout} angle={angle} mode={mode} choose={k=>choose(k,true)}/>}
    <section><h3>跨剧改造</h3><div className="pa-adapt">{item.adapt.map(s=><p key={s}>{s}</p>)}</div><p>{item.avoid}</p></section>
    <details className="pa-prompt"><summary>正向图提示词</summary>
      <button type="button" onClick={copy}>复制提示词</button> <span role="status">{copied}</span><p>{item.prompt}</p>
    </details>
    <section>
      <h3>取材记录</h3><p>{item.observation}</p>
      <p className="pa-fine">{data.origin}　·　时间从各分片起点计算。原片仅供研究，图册展示的是重新设计的环境。</p>
      {item.refs.map(ref=><div className="pa-time" key={ref.disc+ref.ms}>
        <span>第 {ref.disc.slice(1,2)} 部 · CD {ref.disc.slice(3)}</span><code>{discTime(ref.ms)}</code><span>{ref.note}</span></div>)}
      <ul>{item.sources.map(id=>{const [title,url,why]=data.sources[id];return <li key={id}><a href={url} target="_blank" rel="noopener noreferrer">{title} ↗</a>　{why}</li>;})}</ul>
    </section>
  </article>;
}

function coverViews(item:Environment) {
  const rooms=item.layout?.structure?.rooms??[];
  const front=rooms.find(r=>r.views.includes("front"));
  const opposite=front?.kind==="indoor" ? "outdoor" : "indoor";
  const options=item.views.filter(v=>rooms.some(r=>r.kind===opposite && r.views.includes(v.key)));
  const extra=options.find(v=>["inside","outside","counter","lounge"].includes(v.key))??options[0];
  return extra ? [item.views[0],extra] : [item.views[0]];
}

function LibrarySections({data}:{data:PublicCatalog}) {
  const counts={guides:"指南与工作表",background:data.items.length+" 处场地",characters:"暂无资产",props:"暂无资产",other:"暂无资产"};
  return <nav className="pa-sections" aria-label="公共资产分区">
    {PUBLIC_SECTIONS.map(({id,name})=><Link key={id} to={sectionHref(id)}>
      <strong>{name}</strong><span>{counts[id]}</span>
    </Link>)}
  </nav>;
}

function SectionPage({data,section}:{data:PublicCatalog;section:Exclude<PublicSection,"background">}) {
  const name=PUBLIC_SECTIONS.find(item=>item.id===section)!.name;
  return <article className="pa-section-page">
    <Link to={PUBLIC_ASSETS_PATH}>← 公共资产库</Link>
    <h1>{name}</h1>
    {section==="guides"?<>
      <p>按资产类型查看制作方法、登记模板和交付检查。所有章节收在同一份图册里。</p>
      {data.handbook?<div className="pa-guide-list">
        {guideSections(data).map(title=><Link key={title} to={"?book=1#"+encodeURIComponent(headingAnchor(title))}>{title} →</Link>)}
        <Link to="?book=1">图册与指南.md →</Link>
      </div>:<p>尚未发布制作指南。</p>}
    </>:<div className="pa-empty">
      <h2>暂无已入库的{name}</h2>
      <p>这里收录可跨剧复用的资产。单部剧的已有资料仍保留在对应剧目下。</p>
      <Link to={sectionHref("background")}>查看环境资产 →</Link>
    </div>}
  </article>;
}

export default function PublicAssetsPage(): JSX.Element {
  const [data,setData]=useState<PublicCatalog|null>(null);
  const [error,setError]=useState("");
  const [revision,refresh]=useState(0);
  const [params,setParams]=useSearchParams();
  const top=useRef<HTMLDivElement>(null);
  const id=params.get("id")??"";
  const showBook=params.get("book")==="1";
  const section=PUBLIC_SECTIONS.find(value=>value.id===params.get("section"))?.id;
  const renderCode=params.get("render");
  const showingModel=params.has("scout");
  const selectedBranch=[params.get("instance"),params.get("space"),params.get("room"),params.get("state")].join("/");
  const query=params.get("q")??"";
  const group=params.get("category")??"";
  const model=params.get("model")==="1";
  const reload=()=>refresh(r=>r+1);
  useFileChanges(PUBLIC_INDEX, reload, 700);
  useEffect(()=>{
    let live=true;
    loadPublicAssets().then(value=>{if(live){setData(value);setError("");}},
      (err:unknown)=>{if(live)setError(err instanceof Error?err.message:String(err));});
    return ()=>{ live=false; };
  },[revision]);
  useEffect(()=>{const parent=top.current?.closest("main");if(parent&&!showBook&&!showingModel)parent.scrollTop=0;},[id,showBook,renderCode,showingModel,section,selectedBranch]);
  const url=(key:string,value:string)=>{
    const next=new URLSearchParams(params);
    if (key==="model" && value && group && !all.some(a=>a.category===group && a.blender)) next.delete("category");
    if (key==="id") {
      next.delete("room");
      next.delete("space");
      next.delete("state");
      next.delete("view");
      next.delete("scout");
      next.delete("instance");
      if (research) next.set("stage","study");
    }
    if(key==="id" && value) next.delete("category");
    if (key==="id" || key==="category") {
      next.delete("section");
      if(!research && (key==="category" || !value))next.set("section","background");
    }
    if (value) next.set(key,value); else next.delete(key);
    return next;
  };
  const studyMatch=data?.studies?.find(a=>a.id===id);
  const research=!!studyMatch || params.get("stage")==="study";
  const selected=studyMatch??data?.items.find(a=>a.id===id);
  const all=(research?data?.studies:data?.items)??[];
  const available=model?all.filter(a=>a.blender):all;
  const filtered=searchEnvironments(all,query,group,model);
  const pos=filtered.findIndex(a=>a.id===id);
  const matches=!id&&!research ? matchingSpaces(filtered,query) : [];
  if(selected&&renderCode&&!error)return <div className="pa-library" ref={top}>
    <Proof item={selected} code={renderCode}/>
  </div>;
  if(showBook && data?.handbook && !error) return <div className="pa-library" ref={top}>
    <PublicAssetBook key={data.handbook.sha256} data={data} guide={data.handbook}/>
  </div>;
  if(data && !id && !group && !research && section && section!=="background" && !error)
    return <div className="pa-library" ref={top}><SectionPage data={data} section={section}/></div>;
  const root=!section && !research && !group;
  return <div className="pa-library" ref={top}>
    <header className="pa-heading">
      {id?<><Link to={{search:url("id","").toString()}}>← {research?"研究备选":"环境资产"}</Link>
      <div className="pa-row">{pos>0&&<Link to={{search:url("id",filtered[pos-1].id).toString()}}>上一处</Link>}
        {pos>=0&&pos<filtered.length-1&&<Link to={{search:url("id",filtered[pos+1].id).toString()}}>下一处 →</Link>}</div></>
      :<><div><div className="pa-caption">{root?"AI Videos　/　跨剧共享":<Link to={PUBLIC_ASSETS_PATH}>← 公共资产库</Link>}</div><h1>{root?"公共资产库":research?"环境资产 · 研究备选":"环境资产"}</h1></div>
        <div className="pa-row">{data?.handbook&&!research&&<Link to="?book=1">图册与指南.md</Link>}
          <button type="button" onClick={reload}>刷新</button></div></>}
    </header>
    {error && <p role="alert">公共资产读取失败。{error} <button type="button" onClick={reload}>重试</button></p>}
    {!data && !error && <p role="status">正在读取公共资产…</p>}
    {data && (id ? selected ? <Detail data={data} item={selected} key={id}/> : <p role="alert">未找到该资产。请返回目录重新选择。</p>
    : <>
      {root&&<><LibrarySections data={data}/><h2>环境资产</h2></>}
      {research&&<nav className="pa-levels" aria-label="入库状态">
        <Link to={sectionHref("background")}>完整场地　{data.items.length}</Link>
        <Link to="?stage=study" aria-current="page">研究备选　{data.studies?.length??0}</Link>
      </nav>}
      {research && <p className="pa-caution">这里保留取材线索、未定稿的视角和局部模型。缺少完整空间或室内外多角度对照的项目暂不入库。</p>}
      <div className="pa-filter">
        {research?<div className="pa-tabs">{["",...new Set(available.map(a=>a.category))].map(s=><button key={s} type="button" aria-pressed={group===s} onClick={()=>setParams(url("category",s))}>{s||"全部"} <small>{s?available.filter(a=>a.category===s).length:available.length}</small></button>)}</div>:<div className="pa-overview" aria-live="polite">
          <span>{filtered.length} 处场地</span>
          {filtered.some(a=>a.spaces)&&<span>{filtered.reduce((sum,a)=>sum+(a.spaces?Object.keys(a.spaces.nodes).length-2:0),0)} 个子空间</span>}
          <span>{filtered.reduce((sum,a)=>sum+a.views.length,0)} 组机位对照</span>
          {group&&<button type="button" onClick={()=>setParams(url("category",""))}>清除筛选 ×</button>}
        </div>}
        {research && all.some(a=>a.blender) && <label><input type="checkbox" checked={model} onChange={e=>setParams(url("model",e.target.checked?"1":""))}/> 有 Blender 工程</label>}
        <input type="search" aria-label="搜索公共环境" placeholder="场地、建筑、房间或状态" value={query} onChange={e=>setParams(url("q",e.target.value),{replace:true})}/>
      </div>
      {matches.length>0&&<div className="pa-results" aria-label="直达空间">
        <h3>直达空间　{matches.length}</h3>
        {matches.map(m=><Link key={m.href} to={m.href}>{m.label}</Link>)}
      </div>}
      {!filtered.length&&<p>没有匹配的场地。<button type="button" onClick={()=>setParams(research?{stage:"study"}:{section:"background"})}>清空筛选</button></p>}
      <div className="pa-cards">{filtered.map(a=><Link className="pa-tile" key={a.id} to={{search:url("id",a.id).toString()}}>
        <div className="pa-covers">
          {coverViews(a).map(v=><ViewPreview key={v.key} view={v}
            alt={a.name+v.title+(v.key==="front"?"图":"")}/> )}
        </div>
        <div className="pa-tile-body">
          <div className="pa-row"><h2>{a.name}</h2><span className="pa-fine">{a.spaces?
            (Object.keys(a.spaces.nodes).length-2)+" 个子空间 · "+a.views.length+" 个机位":
            a.views.length+" 张"+(a.layout?.structure?" · Blender":a.blender?" · 局部工程":"")}</span></div>
          <div className="pa-caption">{a.type}</div>
          <p>{a.summary}</p>
        </div>
      </Link>)}</div>
    </>)}
  </div>;
}
