import { useFileChanges } from "../lib/fileEvents";
import { angleHref,spaceHref } from "../lib/continuity";
import { Link } from "react-router-dom";
import { SceneShots } from "./SceneShots";
import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import "./SeedanceInputsPage.css";

type Asset = { kind: "audio" | "image" | "video"; purpose?: string; tag: string; role: string; path: string; name: string; sha256: string };
type Shot = {
  environment?: {locationCues?:Array<{frame:number;kind:"连续跟拍"|"硬切";home:string;deck:string;card:string;title:string;space:string;evidence:string}>;space?:string;instance?:string;unit?:string;actionType?:string;deck:string;card:string;title:string;method:string;version:string;gaps:string[];reason:string}; validation?:Check[]; candidates?:Asset[]; missing?:string[]; packages?: Record<string,string>; shot: string; title: string; seconds: number | null; shared: number; group: string; prompt: string | null; inputs: Asset[] };
type Check = { label: string; status: "passed" | "failed" | "pending"; reason?: string };
type Plan = { requested?:string; numbering?:string; draft?:boolean; labels?:Record<string,string>; scenes: string[]; scene: string; title: string; model: string; format: string; version: string; shots?: Shot[]; error?: string; validation?: Check[] };

const tokens = /(^[\u4e00-\u9fff]{2,6}：|@(?:图片|音频|视频)\d+|\d+(?:\.\d+)?[–—-]\d+(?:\.\d+)?秒|(?<=）：)[^\n]+)/gm;

export function HighlightedPrompt({ text }: { text: string }) {
  let dialogue = false;
  return <pre>{text.split(tokens).map((part, index) => {
    if (index % 2 === 0) return part;
    let kind: string;
    if (part.startsWith("@")) kind = "ref";
    else if (/^\d/.test(part)) kind = "time";
    else if (part.endsWith("：")) {
      dialogue = part === "台词：";
      kind = "heading";
    } else if (dialogue) kind = "speech";
    else return part;
    return <mark key={index} className={"seed-" + kind}>{part}</mark>;
  })}</pre>;
}

function mediaUrl(file: Asset) {
  return "/api/media?path=" + encodeURIComponent(file.path) + "&v=" + file.sha256;
}

function Preview({ row, start, close }: { row: Shot; start: number; close: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [at, setAt] = useState(start);
  const size = row.inputs.length;
  const file = row.inputs[at];
  const url = mediaUrl(file);
  const step = (delta: number) => setAt(i => (i + delta + size) % size);
  useEffect(() => {
    const el = dialog.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return <dialog className="seed-preview" ref={dialog} aria-label="原件预览"
    onCancel={close} onClick={e => { if (e.target === e.currentTarget) close(); }}
    onKeyDown={e => {
      if (e.target instanceof HTMLMediaElement) return;
      if (e.key === "ArrowRight") step(1);
      if (e.key === "ArrowLeft") step(-1);
    }}>
    <div className="seed-viewer">
      <header><strong>{row.shot}　{file.tag}　{file.role}</strong>
        <button type="button" onClick={close} aria-label="关闭预览">关闭 ×</button></header>
      <div className="seed-stage" key={url}>
        {file.kind === "image" ? <img src={url} alt={file.role} /> :
          file.kind === "video" ? <video controls autoPlay playsInline src={url} /> :
          <audio controls autoPlay src={url} />}
      </div>
      <footer>
        <button type="button" disabled={size === 1} onClick={() => step(-1)}>← 上一份</button>
        <span aria-live="polite">{at + 1} / {size}　{file.name}</span>
        <button type="button" disabled={size === 1} onClick={() => step(1)}>下一份 →</button>
      </footer>
    </div>
  </dialog>;
}

function Original({ file, open }: { file: Asset; open: () => void }) {
  const url = mediaUrl(file);
  return <figure data-purpose={file.purpose}>
    <figcaption><b>{file.tag}</b> {file.role}</figcaption>
    <button className="seed-open" type="button" aria-label={"预览 " + file.tag} onClick={open}>
      {file.kind === "image" ? <img src={url} alt={file.role} /> :
        file.kind === "audio" ? <><audio preload="metadata" src={url} />▶　试听音频</> :
        <><video muted playsInline preload="metadata" src={url} />▶　预览视频</>}
    </button>
    <div className="seed-file-actions">
      <button type="button" onClick={open}>{file.name}</button>
      <a href={url} download={file.name} title={"SHA-256  " + file.sha256}>下载原件</a>
    </div>
  </figure>;
}

function ShotSection({ row, index, drama }: { row: Shot; index: number; drama:string }) {
  const [preview, setPreview] = useState<number | null>(null);
  const [copy, setCopy] = useState("复制全文");
  async function copyText() {
    if (!row.prompt) return;
    try { await navigator.clipboard.writeText(row.prompt); setCopy("已复制"); }
    catch { setCopy("请手动选择全文"); }
    setTimeout(() => setCopy("复制全文"), 2000);
  }
  const candidates = row.candidates ?? [];
  const previewRow = candidates.length ? {...row,inputs:candidates} : row;
  const env=row.environment;
  return <section id={"seed-" + index}>
    <header><h2><b>{row.shot}</b>　{row.title}</h2>
      {row.seconds == null ? <span>{row.group} · 未通过审核</span> : <span>{row.group} · {row.shared > 1 && row.shared + " 镜合拍 · "}时长 {row.seconds} 秒</span>}
    </header>
    {env && <div className="seed-checks">
      {env.instance ? <Link to={angleHref("ai_videos/"+drama,env.instance,{deck:env.deck,id:env.card})}>环境资产主页 · {env.title} ↗</Link>
        : <span>缺少环境实例 · {env.title}</span>}
      {env.space&&env.instance&&<Link to={spaceHref("ai_videos/"+drama,env.space,env.instance)}>所属空间 ↗</Link>}
      {env.instance && <span>实例 {env.instance} · 起镜 {env.unit?.toUpperCase()} · {env.actionType}</span>}
      <span>母图 {env.version} · 本镜{env.method}</span>
      {env.locationCues?.map(cue=><span key={cue.frame}>
        原片第 {cue.frame} 帧 · {cue.kind}　{env.instance ? <Link to={angleHref("ai_videos/"+drama,env.instance,{deck:cue.deck,id:cue.card})}>{cue.title} ↗</Link> : cue.title}　{cue.evidence}
      </span>)}
      {env.gaps.length>0 && <span>待补 · {env.gaps.join("、")}</span>}
    </div>}
    {row.packages && <div className="seed-checks">{Object.entries(row.packages).map(([name,id]) =>
      <a key={id} href={"/asset-library?drama="+drama+"&subject="+id.split("_")[0]+"&pack="+id}>{name} · {id} ↗</a>)}</div>}
    {row.validation?.some(c=>c.status!=="passed") && <ul className="seed-gaps">
      {row.validation.filter(c=>c.status!=="passed").map(c=><li key={c.label}><strong>{c.label}</strong>　{c.reason}</li>)}
    </ul>}
    <details open><summary>完整 Prompt</summary>
      {row.prompt ? <>
      <button onClick={copyText}>{copy}</button><HighlightedPrompt text={row.prompt} /></> :
        <p>无通过审核的完整 Prompt，无法复制。</p>}
    </details>
    <h3>上传参考 · {row.inputs.length} 份</h3>
    {row.seconds == null && <p>无通过审核的上传清单。</p>}
    {candidates.length>0 && <details open><summary>候选素材 · 仅供核对，不计入上传</summary>
      <div className="seed-files">{candidates.map((file,i)=><Original key={file.tag} file={file} open={()=>setPreview(i)} />)}</div>
    </details>}
    <div className="seed-files">{row.inputs.map((file, i) => <Original key={file.tag} file={file} open={() => setPreview(i)} />)}</div>
    {preview !== null && <Preview row={previewRow} start={preview} close={() => setPreview(null)} />}
  </section>;
}

export default function SeedanceInputsPage() {
  const [params, setParams] = useSearchParams();
  const scene = params.get("scene") || "";
  const [plan, setPlan] = useState<Plan>();
  const [failure, setFailure] = useState("");
  const [revision, refresh] = useState(0);
  const [show,folder,sceneId]=scene.split("/");
  const root=show && folder ? "ai_videos/"+show+"/episodes/"+folder : null;
  useFileChanges(root,paths=>{
    if (paths.some(p=>p==="*" || p===root+"/_internal/scene_assets.json" ||
      p===root+"/_internal/scene_shots/local/"+sceneId+".json" ||
      p===root+"/_internal/scene_reviews/"+sceneId+"/shot_inputs.json" ||
      p.startsWith(root+"/previews/local_"+sceneId+"/"))) refresh(n=>n+1);
  });
  useEffect(() => {
    const controller = new AbortController();
    setPlan(undefined);
    setFailure("");
    fetch("/api/seedance-inputs?scene=" + encodeURIComponent(scene), { signal: controller.signal, cache: "no-store" })
      .then(async res => {
        if (!res.ok) throw Error("无法读取该场输入");
        const data: Plan = await res.json();
        if (!controller.signal.aborted) setPlan({...data,requested:scene});
      }).catch(() => { if (!controller.signal.aborted) setFailure("无法读取该场输入，请从左侧重新进入。"); });
    return () => controller.abort();
  }, [scene,revision]);
  useEffect(() => {
    if (plan?.scene && plan.requested===scene && scene!==plan.scene) setParams(q=>{q.set("scene",plan.scene);return q;}, { replace: true });
  }, [scene, plan?.scene, plan?.requested, setParams]);
  if (!plan) return <p role="status">{failure || "正在核对提示词和参考原件…"}</p>;
  const files = Array.from(new Map(plan.shots?.map(row => [row.group, row.inputs])).values()).flat();
  const count = (kind: string) => files.filter(file => file.kind === kind).length;
  const [drama,episode,key]=plan.scene.split("/");
  const local=plan.numbering==="local-v1" && /^(ep\d+|extra)_(s\d+)$/.exec(key);
  return <div className={local?"seed-unified":"seed-page"}>
    <header className="seed-head"><h1>{local?"场次核对 · Seedance 输入":"Seedance 输入"}</h1>
      {plan.scene && <select aria-label="剧集与场次" value={plan.scene} onChange={e => setParams({ scene: e.target.value })}>
        {plan.scenes.map(id => <option key={id} value={id}>{id === plan.scene && plan.title ? id.split("/")[0] + " / " + plan.title : plan.labels?.[id] || id}</option>)}
      </select>}
    </header>
    {local ? <SceneShots key={plan.scene} path={`ai_videos/${drama}/episodes/${episode}`} inputs={{
      part:local[1],scene:local[2],version:plan.version,info:<>
        <p>{plan.labels?.[plan.scene]} · {plan.draft?"未通过审核":plan.model} {plan.format} · 图片 {count("image")}　视频 {count("video")}　音频 {count("audio")}</p>
        {plan.error && <p role="alert">{plan.error}</p>}
        <div className="seed-checks" aria-label="生成前必验"><strong>Validation · 必验</strong>
          {plan.validation?.map(x=><span key={x.label} data-status={x.status}>{x.label} · {x.status==="passed"?"通过":x.reason || "待验证"}</span>)}
        </div></>,
      render:id=>{
        const i=plan.shots?.findIndex(r=>r.shot.toLowerCase()===id) ?? -1;
        const row=plan.shots?.[i];
        return row ? <div className="seed-page"><ShotSection row={row} index={i} drama={drama}/></div> : <p>本镜输入待核验</p>;
      }
    }}/> : <>
    {plan.validation && <div className="seed-checks" aria-label="生成前必验">
      <strong>Validation · 必验</strong>
      {plan.validation.map(check => <span key={check.label} data-status={check.status}>
        {check.label} · {{passed:"通过",failed:"未通过",pending:"待验证"}[check.status]}
        {check.reason && <small>（{check.reason}）</small>}
      </span>)}
    </div>}
    {plan.error ? <p role="alert">{plan.error}</p> : !plan.shots ? <p>暂无已登记的场次。</p> : <>
      <p title={plan.version}>{plan.draft ? "未通过审核 · 禁止提交 · 以下仅统计通过审核的上传原件" : "拟提交　·　"+plan.model+"　·　"+plan.format}　｜　{plan.shots.length} 镜　图片 {count("image")}　视频 {count("video")}　音频 {count("audio")}</p>
      <nav aria-label="本场镜头">{plan.shots.map((row, i) => <button key={i}
        onClick={() => document.getElementById("seed-" + i)?.scrollIntoView()}>{row.shot}</button>)}</nav>
      {plan.shots.map((row, i) => <ShotSection key={i} row={row} index={i} drama={plan.scene.split("/")[0]} />)}
    </>}
    </>}
  </div>;
}
