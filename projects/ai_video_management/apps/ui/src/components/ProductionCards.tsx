import { Link, useSearchParams } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { reviewHref } from "../lib/reviewNavigation";
import { mediaUrl } from "../api";
import { EnvironmentLibrary } from "./EnvironmentLibrary";
import { innSurveyPair, innWellCaption } from "../lib/innSurvey";
import { angleHref, spaceHref, spacePath, placeHref, registryHref, dramaKey, cardHref, type AssetCatalog, type AssetCard, type Continuity } from "../lib/continuity";
import { AssetFiles } from "./AssetFiles";
import { VoiceComparison } from "./VoiceComparison";
import "./ProductionCards.css";
import "./EnvironmentReview.css";

interface Props { drama: string; book: Continuity; onChange?: () => void }
type Picture = AssetCard["images"][number];
export function ProductionCards({ drama, book, onChange, catalog }: Omit<Props, "book"> & {
  book?: Continuity; catalog?: AssetCatalog;
}) {
  const [params] = useSearchParams();
  const deck = params.get("deck"), id = params.get("id"), instance = params.get("instance");
  if (deck === "library") {
    if (catalog?.navigationOnly) return <p role="status">正在核对环境工程与机位图片…</p>;
    if (params.get("kind") !== "background" || !catalog?.tree || !catalog.sites.length) {
      return <p role="alert">此入口没有已登记的环境空间。<Link to={registryHref(drama)}>查看本剧资产登记</Link></p>;
    }
    return <EnvironmentLibrary tree={catalog.tree} key={params.toString()} drama={drama} sites={catalog.sites}/>;
  }
  const group = book?.groups.find(g => g.id === deck);
  const card = group?.cards.find(c => c.id === id);
  if (params.has("instance") || group?.kind === "background") {
    const site = catalog?.sites.find(s => s.instances.some(i => i.id === instance &&
      i.areas.some(a => a.cards.some(c => c.id === id && c.deck === deck))));
    const state = site?.instances.find(i => i.id === instance);
    const area = state?.areas.find(a => a.cards.some(c => c.id === id && c.deck === deck));
    const space = catalog?.tree && Object.keys(catalog.tree.nodes).find(k => {
      const n = catalog.tree!.nodes[k];
      return n.site === site?.id && n.area === area?.id;
    });
    if (!catalog?.tree || !site || !state || !area || !space || !id) {
      return <p role="alert">未找到匹配的实例和机位。<Link to={placeHref(drama)}>查看登记空间</Link></p>;
    }
    return <RegisteredCamera key={drama + "/" + id + "/" + state.id} drama={drama} id={id}
      tree={catalog.tree} space={space} site={site.id} instance={state.id} reference={card}/>;
  }
  if (!group || !card || !book) return <p role="alert">未找到对应的审看资料。</p>;
  return <Detail onChange={onChange} key={card.id} drama={drama} book={book} card={card} section={group.name} catalog={catalog} />;
}

function TrialReels({ name, trials, archived = false }: {
  name: string; trials: NonNullable<AssetCard["trials"]>; archived?: boolean;
}) {
  const takes = trials.takes.filter(t => Boolean(t.archived) === archived);
  if (!takes.length) return null;
  return <section className="pc-trials" aria-label={archived ? "往期原声试镜" : "Seedance 原声试镜"}>
    <div className="pc-reels">
      {takes.map(t => <figure key={t.code}>
        <video aria-label={name + "试镜 " + t.code} controls playsInline preload="metadata" src={mediaUrl(t.path)} />
        <figcaption><strong>{t.code}</strong>{t.label}<small>{t.seconds} 秒</small></figcaption>
      </figure>)}
    </div>
    <div className="pc-sound">
      <small>Seedance 同期原声　·　9:16</small>
      <h2>同词试镜</h2>
      <p>“{trials.text}”</p>
      <h2>只听声音</h2>
      {takes.map(t => <label key={t.code}>
        {t.code}　{t.label}
        <audio controls preload="metadata" aria-label={t.code + " 原声"} src={mediaUrl(t.audio)} />
      </label>)}
    </div>
  </section>;
}

import {AssetChecklist, type FileState} from "./AssetChecklist";
type SpaceFile={fileState:FileState;path:string;sha256:string;photo?:{width:number;height:number;provider:string}};
type FieldReview = {passed:false;reason:string} | {
  passed:true;
  meshCentres?:Record<string,[string,number,number,number]>;
  stats:{adjacentOnly?:boolean;anchorCount?:number;correctedCount?:number;standing:number;routes:number;blocked:number;poses?:number;opening?:number;
    doorways?:number;crossings?:number;checkpoints?:number;
    doorAngles?:number;doorSections?:number;openAisleMm?:number;quarterAisleMm?:number;westServicePoses?:number;
    areaLights?:number;roofClearanceMm?:number;planCameras?:number;
    frusta?:number;sightlines?:number;routeSamples?:number;clearanceMm?:number;
    recumbentPoses?:number;restViews?:number;rehearsalRoutes?:number;fullTurns?:number;
    doorJars?:number;backJars?:number;westGapMm?:number;southGapMm?:number;
    floorGapMm?:number;panelGapMm?:number;hatchViews?:number;hatchPoses?:number;contactPoses?:number;
    insertFrames?:number;insertViews?:number;insertShots?:number;
    floorSections?:number;sectionAnchors?:number;edgePoses?:number;furnitureGapMm?:number;
    wallViews?:number;trayGapMm?:number;sleeveGapMm?:number;branchPoses?:number;
    poleGapMm?:number;poleSweep?:number;poleSamples?:number;
    tableCups?:number;cupsDown?:number;seatsDown?:number;
    courtAnchors?:number;laneRays?:number;courtXPercent?:number;courtYPercent?:number;
    galleryLoaded?:number;gallerySills?:number;stairPoses?:number;crownMm?:number;
    registerPoses?:number;registerReach?:number;registerGapMm?:number;registerHandMm?:number;
    carryPoses?:number;reachPoses?:number;trayMm?:number;handGapMm?:number;
    deskGapMm?:number;aisleMm?:number;casements?:number;treads?:number;matGapMm?:number};
  files:Record<string,SpaceFile>;
  stills?:Record<string,SpaceFile & {count:number; start:number; end:number; productionKeys?:string[]}>;
  rounds:{verdict:"PASS"|"FAIL"|"INCOMPLETE";routes:number;response:string;blockers:string[];
          walks?:(SpaceFile & {keys:string})[][]}[];
  observations:Record<string,string>;
  limits:string;
};
type StageProject={space?:string;level?:string;sceneName?:string;survey?:{note:string;files:Record<string,SpaceFile>};layout:SpaceFile;missing:string[];status:string;span:number;coords:Record<string,[string,number,number,number]>;title:string;state:string;camera:string;blender:SpaceFile;views:Record<string,SpaceFile>;limitations:string;anchors:string[];materials:string[];
  fieldReview?:FieldReview;
  connections?:{kind:string;deck:string;card:string;title:string}[];
};
type EnvironmentInfo = {
  assetOnly?:boolean;
  card:string; title:string;
  instance:string;
  projects:Record<string,StageProject>;
  previews: Record<string,{path:string;sha256:string}>;
  status:string; simulation:string; limitations:string; missing:string[];
  materials:string[]; anchors:string[]; master:{version:string};
  shots:{instance:string;note:string;scene:string;shot:string;title:string;label:string;image:string}[];
};

function RegisteredCamera({drama, id, tree, space, site, instance, reference}: {
  drama: string; id: string; tree: NonNullable<AssetCatalog["tree"]>; space: string;
  site: string; instance: string; reference?: AssetCard;
}) {
  const [env, setEnv] = useState<EnvironmentInfo>();
  const [error, fail] = useState("");
  const [attempt, retry] = useState(0);
  const [source, setSource] = useState(0);
  const [replaying, setReplaying] = useState(false);
  const actual = reference?.sources[source];
  useEffect(() => {
    const abort = new AbortController();
    const query = new URLSearchParams({drama: dramaKey(drama), card: id});
    void fetch("/api/environment-home?" + query, {signal: abort.signal, cache: "no-store"})
      .then(async res => {
        const data = await res.json();
        if (!res.ok || data?.card !== id || !data.projects?.[instance] ||
            data.projects[instance].level !== site || data.projects[instance].space !== space) {
          throw Error("机位、实例或空间归属不符，请检查环境登记。");
        }
        if (!abort.signal.aborted) setEnv(data);
      }).catch(() => { if (!abort.signal.aborted) fail("环境机位读取失败，请核对实例和空间登记。"); });
    return () => abort.abort();
  }, [drama, id, instance, site, space, attempt]);
  const shots = env?.shots.filter(s => s.instance === instance) ?? [];
  return <article className="pc-page">
    <nav><Link to={placeHref(drama)}>场景背景</Link>
      {spacePath(tree, space).map(k => <span key={k}> / <Link to={spaceHref(drama,k,k !== site &&
        tree.nodes[k].site === site ? instance : undefined)}>{tree.nodes[k].title}</Link>
        {k === site && <> / <Link to={spaceHref(drama,site,instance)}>{env?.projects[instance].state || "实例工程"}</Link></>}
      </span>)}
    </nav>
    {env ? <><h1>{env.title}</h1><SpaceReview env={env} drama={drama}/></>
      : error ? <p role="alert">{error} <button onClick={() => {fail(""); retry(n => n + 1);}}>重新读取</button></p>
      : <p role="status">正在读取实例机位…</p>}
    {actual && <section className="pc-view"><section>
      <h2>实机对照<small>{actual.label}</small></h2>
      {actual.replay && replaying ? <video className="pc-replay" controls autoPlay aria-label="实机回看"
        src={mediaUrl(actual.replay.video)} onLoadedMetadata={e => { e.currentTarget.currentTime = actual.replay!.time; }}/>
        : <a className="pc-image pc-raw" href={mediaUrl(actual.path)} target="_blank" rel="noreferrer">
          <img src={mediaUrl(actual.path)} alt={actual.label}/></a>}
      <div className="pc-options">{reference!.sources.map((item, i) =>
        <button key={item.path + i} aria-pressed={i === source} onClick={() => {setReplaying(false); setSource(i);}}>{item.label}</button>)}
        {actual.replay && <button onClick={() => setReplaying(!replaying)}>{replaying ? "返回实机截图" : "从此处回看实机"}</button>}
      </div>
      <p>{reference!.evidence}</p>
    </section></section>}
    {!!shots.length && !env?.assetOnly && <section>
      <h2>关联镜头 · 所选实例 <small>{shots.length}</small></h2>
      <div className="pc-shots">{shots.map(s => <Link key={s.scene+s.shot}
        to={"/seedance-inputs?" + new URLSearchParams({scene:s.scene,shot:s.shot})}>
        {s.image && <img loading="lazy" src={mediaUrl(s.image)} alt=""/>}<small>{s.note}</small>{s.label}　{s.title}</Link>)}</div>
    </section>}
  </article>;
}

function SpaceReview({env,drama}:{env:EnvironmentInfo;drama:string}){
  const [params,setParams]=useSearchParams();
  const requested=params.get("instance");
  const key=requested||env.instance;
  const [large,zoom]=useState("");
  const [angle,selectAngle]=useState("正向");
  const [clip,selectClip]=useState("");
  const [walk,selectWalk]=useState(0);
  const dialog=useRef<HTMLDialogElement>(null);
  const project=env.projects?.[key];
  if(!project)return <p role="alert">该环境没有此实例，请从资产库重新选择。</p>;
  const field=project.fieldReview;
  const studies:Record<string,SpaceFile>=field?.passed
    ? Object.fromEntries(Object.entries(field.files).map(([name,file])=>["模型 · "+name,file])) : {};
  const stills=field?.passed && !env.assetOnly ? field.stills??{} : {};
  const walks=field?.passed ? field.rounds.flatMap((r,i)=>(r.walks??[]).map((frames,j)=>({
    title:`第 ${i+1} 轮 · 路线 ${j+1}`,frames
  }))) : [];
  const route=walks[walk]??walks[0];
  const frames=Object.fromEntries((route?.frames??[]).map((frame,i)=>{
    const keys=frame.keys.split("").map(k=>({"0":"↙","1":"↖","2":"↗","3":"↘",x:"交互"}[k])).join("");
    return [i?`第 ${i} 帧 · ${keys}`:"起点",frame];
  }));
  const gallery={...project.views,...studies,...stills,...project.survey?.files,...frames};
  const courtProofs=env.assetOnly && key==="yuhang" && env.card==="inn"
    ? Object.entries(project.survey?.files??{}).filter(([name])=>name.startsWith("院落实测 · ")) : [];
  const roomProofs=env.assetOnly && key==="yuhang" && (env.card==="bed" || env.card==="store")
    ? Object.entries(project.survey?.files??{}).filter(([name])=>name.startsWith("暗口实测 · ") || name.startsWith("柜体实测 · ")) : [];
  const blockedViews=new Set([...courtProofs,...roomProofs].map(([name])=>name));
  const researchFiles=blockedViews.size ? Object.fromEntries(Object.entries(project.survey?.files??{})
    .filter(([name])=>!blockedViews.has(name))) : project.survey?.files;
  const show=(name:string)=>{zoom(name);dialog.current?.showModal()};
  const paired=large.startsWith("模型 · ") ? large.slice(5) : "模型 · "+large;
  const surveyPair=env.assetOnly ? innSurveyPair(large,gallery) : undefined;
  const src=(file:SpaceFile)=>"/api/media?"+new URLSearchParams({path:file.path,v:file.sha256});
  const reference=project.views[angle];
  const model=studies["模型 · "+angle];
  const still=stills[clip];
  const sections=env.assetOnly && field?.passed && project.level ? Object.entries(studies)
    .map(([label,file])=>({label,camera:file.path.split("/").at(-1)?.replace(/\.jpg$/,"")}))
    .filter(item=>/^(?:hall_(?:floor|kitchenturn|under|outrooms)|loft_(?:floor|three|locwest|locmiddle|locbed))$/.test(item.camera??"")):[];
  return <section className="engine-review" aria-label="环境实例">
    <header><h2>{project.title} · {project.state}</h2>
      {Object.keys(env.projects).length>1 && Object.entries(env.projects).map(([id,s])=><button key={id} aria-pressed={id===key} onClick={()=>{const q=new URLSearchParams(params);q.set("instance",id);setParams(q,{replace:true});zoom("")}}>{s.state}</button>)}
      {project.level && <Link className="er-instance" to={spaceHref(drama,project.level,key,env.card)}>
        查看实例工程 · 定位到{env.title} →
      </Link>}
    </header>
    {field?.passed && reference?.fileState==="ready" && model?.fileState==="ready" &&
      <section className="er-compare" aria-label="定装与机位对照">
        <div role="group" aria-label="对照视角">
          {Object.keys(project.views).map(name=><button key={name} onClick={()=>selectAngle(name)}
            aria-pressed={name===angle}>{name}</button>)}
        </div>
        {Object.keys(stills).length>0 && <div role="group" aria-label="对照材料">
          <button onClick={()=>selectClip("")} aria-pressed={!still}>同向模型</button>
          {Object.entries(stills).map(([name,item])=><button key={name} onClick={()=>selectClip(name)}
            aria-pressed={clip===name}>{name} · {item.count} 帧</button>)}
        </div>}
        <div className="er-pair">
          <button className="er-proof" onClick={()=>show(angle)}>
            <img src={src(reference)} alt={angle+"定装图"}/><b>写实定装 · {angle}</b>
          </button>
          {still ? <button className="er-proof" onClick={()=>show(clip)}>
            <img src={src(still)} alt={clip}/><b>{clip} · {Math.floor(still.start)}–{Math.floor(still.end)} 秒</b>
          </button> : <button className="er-proof" onClick={()=>show("模型 · "+angle)}>
            <img src={src(model)} alt={angle+"取景模型"}/><b>Blender 取景 · 只用于核对空间</b>
          </button>}
        </div>
        {still?.productionKeys?.length ? <p>本组原片镜号 · {still.productionKeys.join("、")}</p> : null}
        {still && <p>{field.observations["材质与光色"]}</p>}
      </section>}
    <AssetChecklist rows={[
      ...Object.entries(project.views).map(([n,f])=>({name:n==="广角空间总览"?"广角全景":n.startsWith("写实")?"环境母图":n,fileState:f.fileState})),
      {name:"Blender 模型",fileState:project.blender.fileState},{name:"空间布局文件",fileState:project.layout.fileState}
    ]} pending={project.missing} accepted={project.status==="current"}/>
    {!!sections.length && <nav className="er-projects er-sections" aria-label="楼层与通道">
      {sections.map(({label,camera})=>{
        const [room,pose]=camera!.split("_");
        const href=spaceHref(drama,project.level!,key,room)+"&pose=view-"+pose;
        return <span key={label}>
          <button onClick={()=>show(label)}>{label.slice(5)}</button>
          <Link to={href} aria-label={"在实例工程中查看"+label.slice(5)}>Blender ↗</Link>
        </span>;
      })}
    </nav>}
    {!!project.connections?.length && <nav className="er-projects" aria-label="相连空间">
      {project.connections.map(c=>{
        const q=new URLSearchParams(params);
        q.set("deck",c.deck);q.set("id",c.card);q.set("instance",key);
        return <Link key={c.kind+c.card} to={{search:q.toString()}}>经{c.kind}前往{c.title} →</Link>;
      })}
    </nav>}
    {field && <section className="er-study" aria-label="实机复走与独立复核">
      <header><h3>实机复走与独立复核</h3>
        <strong data-passed={field.passed}>{field.passed?"本版画面复核通过":field.reason}</strong>
      </header>
      {field.passed && <>
        {field.stats.adjacentOnly && <p>这间客房是补景，实机未找到独立入口。游戏数据只取自相邻的{project.space==="yuhang.lower"?"厨房":"大堂"}。房内动线按整楼模型复测。</p>}
        <p>{field.rounds.length} 轮独立复核 · {field.stats.adjacentOnly?"相邻区域 ":""}{field.stats.standing} 可站点 · {field.stats.routes} 相邻通路 · {field.stats.blocked} 实机阻挡点
          {field.stats.opening ? <> · {field.stats.opening} 次开合采样</> : null}
          {field.stats.poses ? <> · {field.stats.poses} 个采样姿态</> : null}
        </p>
        {field.stats.panelGapMm && field.stats.floorGapMm ?
          <p>床架距洞口 {field.stats.floorGapMm} 毫米，距盖板 {field.stats.panelGapMm} 毫米 · {field.stats.hatchViews} 张对照图 · {field.stats.hatchPoses} 个等身过口姿态 · {field.stats.contactPoses} 次净空测试</p> : null}
        {!env.assetOnly && field.stats.insertFrames ? <p>暗口接戏 · EP01 第 42–46 镜 · 已拍 {field.stats.insertShots} 镜共 {field.stats.insertFrames} 帧对照 · {field.stats.insertViews} 张同机位开合图</p> : null}
        {field.stats.poleSweep ? <p>杆顶到盖板最小间距 {field.stats.poleGapMm} 毫米 · 往复 {field.stats.poleSweep} 个位置 · 杆端测距 {field.stats.poleSamples?.toLocaleString("zh-CN")} 次</p> : null}
        {field.stats.tableCups ? <p>中间茶席 · 四条长凳、一把壶、{field.stats.tableCups} 只杯子 · {field.stats.cupsDown === 0 && field.stats.seatsDown === 0 ? "茶杯与长凳均直立" : `翻倒茶杯 ${field.stats.cupsDown} 只、长凳 ${field.stats.seatsDown} 条，桌上有茶渍`}</p> : null}
        {field.stats.courtAnchors ? <p>院落与巷口 · 核对 {field.stats.courtAnchors} 处陈设和 {field.stats.laneRays} 条视线</p> : null}
        {field.stats.floorSections ? <p>整栋剖面 · 本页含 {field.stats.floorSections} 个视角，核对两层 {field.stats.sectionAnchors} 个位置</p> : null}
        {field.stats.edgePoses ? <p>中客房 · 进出与绕椅共 {field.stats.edgePoses} 个姿势，身体与陈设最近约 {field.stats.furnitureGapMm} 毫米</p> : null}
        {field.stats.wallViews ? <p>西客房 · 用 {field.stats.wallViews} 个视角核对双窗、衣柜、盆栽和床</p> : null}
        {field.stats.trayGapMm ? <p>端盘复测 · 托盘和碗离布景最近约 {field.stats.trayGapMm} 毫米{field.stats.sleeveGapMm ? "，袖口最近约 "+field.stats.sleeveGapMm+" 毫米" : ""}</p> : null}
        {field.stats.branchPoses ? <p>巷道延伸 · {field.stats.branchPoses} 个行走与转身姿势，含街口往返</p> : null}
        {field.stats.aisleMm && field.stats.deskGapMm && <p>布景实测 · 两架间宽 {field.stats.aisleMm/1000} 米 · 案椅间距约 {Math.round(field.stats.deskGapMm/10)} 厘米 · 四扇窗开合取样 {field.stats.casements} 次</p>}
        {field.stats.treads && field.stats.matGapMm && <p>布景实测 · 柴垛 {field.stats.treads} 级 · 灰褐方物离踏面前沿约 {Math.round(field.stats.matGapMm/10)} 厘米</p>}
        {field.stats.doorJars && field.stats.westGapMm && field.stats.southGapMm ?
          <p>布景酒坛 · 靠门 {field.stats.doorJars} 只 · 后排 {field.stats.backJars} 只 · 门侧坛心距南北 {field.stats.westGapMm/10} 厘米，东西 {field.stats.southGapMm/10} 厘米</p> : null}
        {field.stats.doorways && field.stats.crossings && field.stats.checkpoints &&
          <p>整楼通行 · {field.stats.doorways} 个门洞 · {field.stats.crossings} 段路线 · {field.stats.checkpoints.toLocaleString('zh-CN')} 个采样位置</p>}
        {field.stats.routeSamples ? <p>本区走位 · {field.stats.routeSamples.toLocaleString('zh-CN')} 个采样位置 · 中心线离障碍最近 {field.stats.clearanceMm} 毫米</p> : null}
        {field.stats.rehearsalRoutes ? <p>等身替身 · {field.stats.rehearsalRoutes} 条路线 · {field.stats.fullTurns} 处完整回身 · 逐姿态核对衣袖、靴底和门槛</p> : null}
        {field.stats.doorAngles ? <p>卧房双门 · 实测 {field.stats.doorAngles} 个开启角度、{field.stats.doorSections} 个北廊截面。开到 90° 时最窄 {field.stats.quarterAisleMm} 毫米，贴墙全开后 {field.stats.openAisleMm} 毫米。</p> : null}
        {field.stats.westServicePoses ? <p>从梯头端盘进出西客房 · 穿过北廊、转角与门槛共 {field.stats.westServicePoses} 个姿态</p> : null}
        {field.stats.galleryLoaded ? <p>端盘经过回廊 {field.stats.galleryLoaded} 个姿态 · 三处门槛 {field.stats.gallerySills} 个姿态 · 上下楼 {field.stats.stairPoses} 个双脚落地姿态 · 头顶最小余量 {field.stats.crownMm} 毫米</p> : null}
        {field.stats.registerPoses ? <p>柜台入口最窄 {field.stats.registerGapMm} 毫米 · 绕至柜后 {field.stats.registerPoses} 个姿态 · 探手 {field.stats.registerReach} 个姿态 · 手停在账册上方 {field.stats.registerHandMm} 毫米</p> : null}
        {field.stats.carryPoses ? <p>大堂至灶前 · 端直径 {field.stats.trayMm} 毫米的木盘走位 {field.stats.carryPoses} 个姿态 · 空手探锅 {field.stats.reachPoses} 个姿态 · 末姿手指下方距锅面 {field.stats.handGapMm} 毫米</p> : null}
        {field.stats.recumbentPoses ? <p>卧姿排演 · {field.stats.recumbentPoses} 种卧姿 · {field.stats.restViews} 个取景角度</p> : null}
        {field.stats.frusta ? <p>机位遮挡 · {field.stats.frusta} 个视角 · {field.stats.sightlines?.toLocaleString('zh-CN')} 条取景射线</p> : null}
        {field.stats.areaLights ? <p>整楼复测 · {field.stats.planCameras} 个俯视机位 · {field.stats.areaLights} 盏室内面光源 · 灯面到瓦面最小垂直距离 {field.stats.roofClearanceMm} 毫米</p> : null}
        <details><summary>逐项核对与历次修订</summary>
          <dl>{Object.entries(field.observations).map(([title,body])=><div key={title}><dt>{title}</dt><dd>{body}</dd></div>)}</dl>
          <ol>{field.rounds.map((r,index)=><li key={index}>
            <b>第 {index+1} 轮 · {r.verdict==="PASS"?"通过":r.verdict==="INCOMPLETE"?"未完成":"退回"} · {r.routes} 条路线</b>
            {r.blockers.map(b=><p key={b}>{b}</p>)}<p>{r.response}</p>
          </li>)}</ol>
        </details>
        {route && <details className="er-walks">
          <summary>本版两轮实机复走 · {walks.length} 条路线</summary>
          <label>复核路线
            <select value={walk} onChange={e=>selectWalk(Number(e.target.value))}>
              {walks.map((r,i)=><option key={r.title} value={i}>{r.title}</option>)}
            </select>
          </label>
          <p>按复核者的实际操作顺序排列。箭头表示按键方向，原地停留可能是遇到了障碍。</p>
          <div className="er-walk-strip">{Object.entries(frames).map(([name,image])=>
            <button type="button" className="er-proof" key={name} onClick={()=>show(name)}>
              <img loading="lazy" src={src(image)} alt={route.title+" · "+name}/><b>{name}</b>
            </button>)}</div>
        </details>}
        <p>{field.limits}</p>
      </>}
    </section>}
    <p>材质 · {project.materials.join("、")}</p>
    <p>地点 {project.level||key} · Blender 场景 {project.sceneName||key} · 机位 {project.camera}　{project.limitations}</p>
    {env.assetOnly ? <p>整栋客栈共用一份实例工程。写实定装用于核对材质和光色，Blender 用于核对尺度、布局和通行关系。坐标按实例布局与物件实测值显示。</p> :
      <p>同一实例内的所有楼层和房间共用工程。高清图库仅收 Codex 原图，未补齐的机位留空。坐标以 Blender 布局文件为准。</p>}
    {project.survey && <section aria-label="勘景对照">
      <h3>实机取材对照</h3>
      <p>{project.survey.note}</p>
      <div className="er-views">{Object.entries({...researchFiles,"本版广角":project.views["广角空间总览"]}).map(([name,file])=>
        <button key={name} className="er-proof" disabled={file.fileState!=="ready"} onClick={()=>{zoom(name==="本版广角"?"广角空间总览":name);dialog.current?.showModal()}}>
        {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name}{file.fileState!=="ready"&&" · 失效"}</b></button>)}</div>
      <p>实机帧供核对方位与陈设。游戏中的距离按布景比例估算。</p>
    </section>}
    {courtProofs.length>0 && <section aria-label="院落与门轴">
      <h3>院落与门轴</h3>
      <p>{innWellCaption(project.coords)}</p>
      <div className="er-views">{courtProofs.map(([name,file])=>
        <button key={name} className="er-proof" disabled={file.fileState!=="ready"} onClick={()=>show(name)}>
          {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name.slice(7)}{file.fileState!=="ready"&&" · 失效"}</b>
        </button>)}</div>
      <p>剖视图上北下南。井边的蓝布盆和褐布盆分别随两位洗衣妇出现，院东的浅盆与木桶单独摆放。</p>
    </section>}
    {roomProofs.length>0 && <section aria-label="柴房与卧房的暗口">
      <h3>柴房与卧房的暗口</h3>
      <p>柴房西侧的踏木通往二楼床尾。选中「暗板 · 提起（X 轴 −88°）」调整局部 X 轴旋转。0° 闭合，−88° 开启。对照下图检查木纹、板边和开口位置。</p>
      <div className="er-views">{roomProofs.filter(([name])=>name.startsWith("暗口实测")).map(([name,file])=>
        <button key={name} className="er-proof" disabled={file.fileState!=="ready"} onClick={()=>show(name)}>
          {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name.slice(7)}{file.fileState!=="ready"&&" · 失效"}</b>
        </button>)}</div>
      <p>图中展示开合端点。勘景时检查踏面、梁下净空和楼上落脚区。连续攀爬、抓握和动作衔接由动作设计另行验证。</p>
      {roomProofs.filter(([name])=>name.startsWith("柜体实测")).map(([name,file])=>
        <div key={name}>
          <h3>西墙三屉柜</h3>
          <p>整楼工程内已装好三只抽屉。展开「卧房 · 可动三屉柜」，选上、中或下屉的控制物体，依次按 G 和 X 向外拉。面板、屉身与铜环一起移动，最多拉出 25 厘米。</p>
          <div className="er-views"><button className="er-proof" disabled={file.fileState!=="ready"} onClick={()=>show(name)}>
            {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name.slice(7)}{file.fileState!=="ready"&&" · 失效"}</b>
          </button></div>
        </div>)}
    </section>}
    <h3>Codex 高清环境图 · {Object.values(project.views).filter(f=>f.fileState==="ready").length}/5</h3>
    <div className="er-views">{Object.entries(project.views).map(([name,file])=>
      <button className="er-tile" key={name} disabled={file.fileState!=="ready"} onClick={()=>{zoom(name);dialog.current?.showModal()}}>
        {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name} · {file.photo ? file.photo.width+" × "+file.photo.height : "待补"}</b></button>)}</div>
    {field?.passed && <section aria-label="Blender 机位对照">
      <h3>Blender 机位对照</h3>
      <p>点击查看大图。五个主视角可与上方定装图切换对照。模型画面仅用于排练和取景。</p>
      <div className="er-views">{Object.entries(studies).map(([name,file])=>
        <button className="er-proof" key={name} onClick={()=>show(name)}>
          <img loading="lazy" src={src(file)} alt={name}/><b>{name}</b>
        </button>)}</div>
    </section>}
    <details><summary>固定物与推定坐标 · {project.anchors.length} 项 · 米</summary>
      {field?.passed && field.stats.anchorCount ? <p>工程内已逐一核对 {field.stats.anchorCount} 个物件的几何边界。{field.stats.correctedCount ? Object.keys(field.meshCentres??{}).join("、")+"的物件原点在几何体外，表中采用外接框中心。" : ""}</p> : null}
      <table><thead><tr><th>物件</th><th>Blender ID</th><th>X 东</th><th>Y 北</th><th>Z 高</th></tr></thead>
      <tbody>{Object.entries(project.coords).map(([label,[id,x,y,z]])=><tr key={label}><td>{label}</td><td>{id}</td><td>{x}</td><td>{y}</td><td>{z}</td></tr>)}</tbody></table>
    </details>
    <dialog className="er-zoom" ref={dialog} onClick={e=>{if(e.target===dialog.current)dialog.current.close()}}>
      <header>{env.title} · {frames[large] && <>{route.title} · </>}{large}
        {surveyPair ? <button onClick={()=>zoom(surveyPair.key)}>{surveyPair.title}</button>
          : gallery[paired]?.fileState==="ready" && <button onClick={()=>zoom(paired)}>{large.startsWith("模型 · ")?"查看定装图":"查看同向模型"}</button>}
        <button onClick={()=>dialog.current?.close()}>关闭</button>
      </header>
      {gallery[large] && <img src={src(gallery[large])} alt={large}/>}
      <footer>{Object.keys(gallery).filter(n=>gallery[n].fileState==="ready" && Boolean(frames[n])===Boolean(frames[large])).map(n=><button key={n} onClick={()=>zoom(n)} aria-pressed={n===large}>{n}</button>)}</footer>
    </dialog>
  </section>
}

function Detail({ drama, book, card, section, onChange, catalog }: Props & { card: AssetCard; section: string; catalog?: AssetCatalog }) {
  const [index, setIndex] = useState(0);
  const [view, setView] = useState(0);
  const study = card.studies?.groups[view] ?? card.studies?.groups[0];
  const [paired, setPaired] = useState(false);
  const [source, setSource] = useState(0);
  const [replaying, setReplaying] = useState(false);
  const [zoom, setZoom] = useState<Picture | null>(null);
  const modal = useRef<HTMLDialogElement>(null);
  const page = useRef<HTMLElement>(null);
  const active = card.images[index];
  const actual = card.sources[source];
  const cards = book.groups.flatMap(g => g.cards.map(c => {
    if (g.kind !== "background") return { ...c, href: cardHref(drama, g.id, c.id) };
    const matches = catalog?.sites.flatMap(site => site.instances.flatMap(state =>
      state.areas.flatMap(area => area.cards.filter(view => view.id === c.id && view.deck === g.id)
        .map(view => ({ site, href: angleHref(drama, state.id, view) }))))) || [];
    // A reference can identify a location without specifying which story state to use.
    const href = matches.length === 1 ? matches[0].href : matches.length > 1
      ? spaceHref(drama, matches[0].site.id) : undefined;
    return { ...c, href };
  }));
  const here = cards.findIndex(c => c.id === card.id);
  const lookup = (target: string) => cards.find(c => c.id === target);
  useEffect(() => {
    const main = page.current?.closest("main");
    if (main) main.scrollTop = 0;
  }, []);
  const picture = (p: Picture, raw = false) =>
    <button className={"pc-image" + (raw ? " pc-raw" : "")} onClick={() => { setZoom(p); modal.current?.showModal(); }}
      aria-label={"放大" + p.label}><img src={mediaUrl(p.path)} alt={p.label} /></button>;
  function gallery(pictures: Picture[], value: number, choose: (value: number) => void) {
    if (pictures.length < 2) return null;
    return <div className="pc-options">{pictures.map((p, i) =>
      <button key={p.path} aria-pressed={i === value} onClick={() => choose(i)}>{p.label}</button>)}</div>;
  }
  const choice = card.voiceTest?.takes.find(t => t.code === card.voiceTest?.chosen);
  const original = card.audition && <section className="pc-actor" aria-label="人物试镜">
      <video aria-label={card.name + "试镜"} controls playsInline preload="metadata"
        src={mediaUrl(card.audition.path)} />
      <strong>{card.audition.label}</strong>
      <small>9:16　·　{card.audition.seconds} 秒　·　同期原声{choice && "（未配 " + choice.code + "）"}</small>
      <p>“{card.audition.text}”</p>
    </section>;
  const earlier = <>
    {card.duet && <div className="pc-options pc-modes">
      <button aria-pressed={!paired} onClick={() => setPaired(false)}>独白试音</button>
      <button aria-pressed={paired} onClick={() => setPaired(true)}>{card.duet.title}</button>
    </div>}
    {card.audio?.length ? <section className="pc-audio" aria-label="试音">
      {card.audio.map(track => <div key={paired ? track.paired : track.path}><strong>{track.label}</strong>
        <audio controls preload="metadata" aria-label={track.label} src={mediaUrl(paired && track.paired ? track.paired : track.path)} />{!paired && <p>{track.text}</p>}</div>)}
    </section> : null}
    {paired && card.duet && <div className="pc-duet">{picture({ label: card.duet.title, path: card.duet.image })}<div>{card.duet.lines.map(line => <p key={line}>{line}</p>)}</div></div>}
  </>;
  return <article ref={page} className="pc-page" onPlayCapture={event => {
    page.current?.querySelectorAll<HTMLMediaElement>("audio,video").forEach(media => {
      if (media !== event.target && !media.paused) media.pause();
    });
  }}>
    <header className="pc-top">
      <div>{book.title}　/　{section}</div><small>{here + 1} / {cards.length}</small>
    </header>
    <div className="pc-head">
      <h1>{card.name}<span>{card.role}</span></h1>
      {card.casting && <Link className="pc-primary" to={reviewHref(drama, "game", {
        scene: card.casting.scene, view: "casting", who: card.casting.character,
      })}>{card.casting.label}</Link>}
      {card.lines?.length ? <small>{card.lines.length} 句对白</small> : null}
    </div>
    {book.groups.some(g=>g.kind==="characters" && g.cards.includes(card)) &&
      (book.groups.some(g=>g.id==="npc120" && g.cards.includes(card))
        ? <p>游戏原页 · 仅供研究，未按角色身份核验制作包。</p>
        : <Link className="pc-primary" to={registryHref(drama, "角色",
            card.id === "leafimp" ? "c72" : card.id === "leafspirit" ? "c73" : card.id)}>查看人物资产包与验收状态 ↗</Link>)}
    {card.studies && study && <section aria-label={card.studies.title} className="pc-studies">
      <h2>{card.studies.title}<small>仅供审看 · 未加入生成包</small></h2>
      <p>{card.studies.note}</p>
      {card.studies.groups.length > 1 && <div className="pc-options" role="group" aria-label="对照角度与表情">
        {card.studies.groups.map((g, i) => <button key={g.label} aria-pressed={study === g}
          onClick={() => setView(i)}>{g.label}</button>)}
      </div>}
      <div className="pc-study-grid" data-count={study.pictures.length}>
        {study.pictures.map(p => <figure key={p.path}>
          {picture(p)}<figcaption>{p.label}</figcaption>
        </figure>)}
      </div>
    </section>}
    {card.trials && <TrialReels name={card.name} trials={card.trials} />}
    <div className={card.audition && !card.trials ? "pc-screen" : undefined}>
    {!card.trials && original}
    <div className="pc-visuals">
    {choice && <section className="pc-sound" aria-label="已选声线">
      <strong>试剪在用　{choice.code} · {choice.label}</strong>
      {card.lines?.map(line => line.audio && <div className="pc-clip" key={line.scene + line.shot}>
        <Link to={reviewHref(drama, "board", { scene: line.scene, shot: line.shot })}>
          <small>第 {line.scene.slice(1)} 场 · 第 {line.shot.slice(2)} 镜</small>{line.text}
        </Link>
        <audio aria-label={choice.code + " " + line.shot} controls preload="metadata" src={mediaUrl(line.audio)} />
      </div>)}
    </section>}
    {card.trials?.takes.some(t => t.archived) && <details className="pc-old-audio" onToggle={e => {
      if (!e.currentTarget.open) {
        e.currentTarget.querySelectorAll<HTMLMediaElement>("audio,video").forEach(el => {
          if (!el.paused) el.pause();
        });
      }
    }}>
      <summary>往期同词试镜 · {card.trials.takes.filter(t => t.archived).map(t => t.code).join(" / ")}</summary>
      <TrialReels name={card.name} trials={card.trials} archived />
    </details>}
    {card.screenTestAudio && <section className="pc-audio" aria-label="定妆原声">
        <div><strong>{card.audition?.label} · 同期声</strong>
          <audio controls preload="metadata" aria-label="定妆同期声" src={mediaUrl(card.screenTestAudio)} />
        </div>
    </section>}
    {card.voiceOptions && <section aria-label="候选声线">
      <h3>同词试音 · 待选</h3>
      <p>{card.voiceOptions.text}</p>
      <div className="pc-audio">
        {card.voiceOptions.takes.map(t => <div key={t.path}>
          <strong>{t.label}</strong>
          <audio controls preload="metadata" aria-label={t.label} src={mediaUrl(t.path)} />
        </div>)}
      </div>
      <div className="pc-clip">
        <strong>按顺序连听</strong>
        <audio controls preload="metadata" aria-label="按顺序连听" src={mediaUrl(card.voiceOptions.playlist)} />
      </div>
    </section>}
    {card.previousAudition ?
      <details className="pc-old-audio" onToggle={e => {
        if (!e.currentTarget.open) e.currentTarget.querySelectorAll<HTMLMediaElement>("audio,video")
          .forEach(el => { if (!el.paused) el.pause(); });
      }}>
        <summary>对比旧版试镜与试音</summary>
        <div className="pc-screen">
          <section className="pc-actor">
            <video aria-label={card.name + "旧版试镜"} controls playsInline preload="none" src={mediaUrl(card.previousAudition.path)} />
            <strong>{card.previousAudition.label}</strong>
            <p>“{card.previousAudition.text}”</p>
          </section>
          {earlier}
        </div>
      </details>
    : card.trials || choice ? <details className="pc-old-audio">
      <summary>{choice ? "对比其他声线与原声" : "初选试镜与早期试音"}</summary>
      <div className={card.trials ? "pc-screen" : undefined}>
        {card.trials && original}
        <div>{card.voiceTest && <VoiceComparison test={card.voiceTest} />}{earlier}</div>
      </div>
    </details> : card.voiceTest ? <>
      <VoiceComparison test={card.voiceTest} />
      <details className="pc-old-audio"><summary>早期试音与对戏</summary>{earlier}</details>
    </> : card.screenTestAudio && card.audio?.length ?
      <details className="pc-old-audio"><summary>定妆前试音</summary>{earlier}</details> : earlier}
    {(active || actual) && <div className={"pc-view" + (card.pins || !actual ? " pc-pano" : "")}>
      {active && <section>
        <h2>{active.label}<small>点图放大</small></h2>
        <div className="pc-stage">
          {picture(active)}
          {index === 0 && card.pins?.map(pin => {
            const to = lookup(pin.target);
            return to?.href && <Link key={pin.target} to={to.href} className="pc-pin"
              style={{ left: pin.x + "%", top: pin.y + "%" }}>{pin.title}</Link>;
          })}
        </div>
        {gallery(card.images, index, setIndex)}
        <p>{card.summary}</p>
      </section>}
      {actual ? <section>
        <h2>实机对照<small>{actual.label}</small></h2>
        {actual.replay && replaying
          ? <video className="pc-replay" controls playsInline preload="auto" aria-label={"实机回看 " + actual.label}
              key={actual.path} src={mediaUrl(actual.replay.video)}
              onLoadedMetadata={event => { event.currentTarget.currentTime = actual.replay!.time; }} />
          : picture(actual, true)}
        {gallery(card.sources, source, setSource)}
        {actual.replay && <div className="pc-options">
          <button type="button" aria-pressed={replaying} onClick={() => setReplaying(!replaying)}>
            {replaying ? "返回实机截图" : "从此处回看实机"}
          </button>
        </div>}
        <p>{card.evidence}</p>
      </section> : null}
    </div>}
    </div>
    </div>
    <AssetFiles card={card} onChange={onChange} />
    {card.lines?.length ? <details className="pc-lines">
      <summary>逐句对白 · {card.lines.length}</summary>
      {card.lines.map(line => <div key={line.scene + line.shot} className={line.audio && !choice ? "pc-clip" : undefined}>
        <Link to={reviewHref(drama, "board", { scene: line.scene, shot: line.shot })}>
          <small>{line.scene.toUpperCase()}　{line.shot}</small><span>{line.text}</span>
        </Link>
        {line.audio && !choice && <audio controls preload="none" aria-label={card.name + " " + line.scene + " " + line.shot}
          src={mediaUrl(line.audio)} />}
      </div>)}
    </details> : null}
    {card.plans?.length ? <section><h2>空间与机位</h2>
      <div className="pc-plans">{card.plans.map(plan => <div key={plan.path}>{picture(plan)}<p>{plan.label}</p></div>)}</div>
    </section> : null}
    {!!card.related.length && <nav className="pc-related" aria-label="关联资料"><strong>相关卡片</strong>
      {card.related.map(key => { const to = lookup(key); return to?.href && <Link key={key} to={to.href}>{to.name}</Link>; })}</nav>}
    <section>
      <h2>{card.shots.length ? "关联分镜" : "储备资料 · 暂未入镜"}<small>{card.shots.length || ""}</small></h2>
      <div className="pc-shots">{card.shots.map(s => <Link to={reviewHref(drama, "board", { scene: s.scene, shot: s.shot })}
        key={s.scene + s.shot}><img loading="lazy" src={mediaUrl(s.image)} alt="" />{s.scene.toUpperCase()}　{s.title}</Link>)}</div>
    </section>
    <dialog aria-label="查看原图" className="pc-dialog" ref={modal} onClick={e => { if (e.target === modal.current) modal.current.close(); }}>
      <div><strong>{zoom?.label}</strong><button onClick={() => modal.current?.close()}>关闭　×</button></div>
      {zoom && <img src={mediaUrl(zoom.path)} alt={zoom.label} />}
    </dialog>
  </article>;
}
