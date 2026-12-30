import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { fetchFile, mediaUrl } from "../api";
import type { FidelityEntry } from "../lib/continuity";
import "./Fidelity.css";

interface Fact {
  id: string; title: string; state: string; parts: number[]; from: number; to: number; at: number;
  shots: string[]; show: string; source: string; screen: string; decision: string; owner: string; tests: number[];
}
interface Part {
  chapter: string; shot: string;
  title: string; t: number; end: number; frames: number; local: number; wide: number; scatter: number; run: string;
  events: { t: number; type: string; code: number }[];
}
interface Report {
  frames: number; game: string; preview: string; original: string; cut: string; revision: string; rows: Fact[];
  evidence: Record<string,string>; parts: Part[]; reviews: { text: string }[];
  shots: Record<string, { t: number; end: number; title: string; group: string; prompt: string; camera: string; picture: string; ref: string }>;
  signal?: { period: number; levels: { t: number; levels: number[] }[]; measured: Record<string,number>; contradictions: string[] };
}

async function checked(path: string, digest: string) {
  const { content } = await fetchFile(path);
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(content));
  if (Array.from(new Uint8Array(hash), x => x.toString(16).padStart(2, "0")).join("") !== digest)
    throw Error("资料版本已改变，请重新核对后再审看。");
  return JSON.parse(content);
}

export default function Fidelity({ entry, drama }: { entry: FidelityEntry; drama: string }) {
  const [report, setReport] = useState<Report>();
  const [error, setError] = useState("");
  useEffect(() => {
    let live = true;
    async function load() {
      const doc: Report = await checked(entry.path, entry.digest);
      const local = (s: string) => s.startsWith(drama + "/") && !s.includes("..") && !s.includes("\\");
      if (![doc.game, doc.preview, doc.original, doc.cut, ...Object.values(doc.shots).flatMap(s => [s.ref, s.picture])].every(local))
        throw Error("素材路径已失效");
      await Promise.all([doc.game, doc.preview].map(base => checked(base+"/preview.json", doc.evidence[base+"/preview.json"])));
      if (live) setReport(doc);
    }
    void load().catch(e => { if (live) setError(e instanceof Error ? e.message : "无法载入原作资料"); });
    return () => { live = false; };
  }, [entry, drama]);
  if (error) return <p role="alert">原作还原度　{error}</p>;
  return report ? <Review data={report} title={entry.title}/> : <p role="status">正在核对实机与预演版本…</p>;
}

const time = (t: number) => Math.floor(t/60).toString().padStart(2,"0") + ":" + (t%60).toFixed(2).padStart(5,"0");
function goto(base: string, key: string) {
  const [scene, shot] = key.split("_");
  return "/episode-preview?" + new URLSearchParams({ path: base, scene, shot });
}

function Clip({ path, at, start, end, href, label, children, zoomAt }: {
  path: string; zoomAt?: string; at: number; start: number; end: number; href: string; label: string; children?: React.ReactNode;
}) {
  const ref = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);
  const [slow, setSlow] = useState(false);
  const [failed, setFailed] = useState(false);
  const [zoom,setZoom] = useState(false);
  function play() {
    const v = ref.current!;
    if (!v.paused) { v.pause(); return; }
    v.currentTime = start;
    void v.play().catch(() => setFailed(true));
  }
  useEffect(() => {
    const v = ref.current!;
    if (v.readyState) { v.pause(); v.currentTime = at; }
  }, [at]);
  return <section className="fd-film">
    <header><b>{label}</b><Link to={href}>完整时间轴 ↗</Link></header>
    <div className="fd-screen"><video style={zoom && zoomAt ? {transformOrigin:zoomAt,transform:"scale(2.65)"}:undefined} ref={ref} muted playsInline preload="metadata" aria-label={label} src={mediaUrl(path)}
      onLoadedMetadata={e => {e.currentTarget.currentTime=at;}}
      onPlay={()=>setPlaying(true)} onPause={()=>setPlaying(false)} onError={()=>setFailed(true)}
      onTimeUpdate={e=>{const v=e.currentTarget; if (v.currentTime >= end && !v.paused) v.currentTime=start;}}
      onClick={play}/></div>
    <footer><button onClick={play}>{playing ? "暂停" : "▶ 循环片段"}</button>
      <button aria-pressed={slow} onClick={()=>{ref.current!.playbackRate=slow?1:.5;setSlow(!slow);}}>0.5×</button>
      {zoomAt && <button aria-pressed={zoom} onClick={()=>setZoom(!zoom)}>{zoom?"全景":"放大砖面"}</button>}
      <small>{time(start)} – {time(end)}</small></footer>
    {failed && <p role="alert">无法播放，请检查本机素材。</p>}{children}
  </section>;
}

function Review({data,title}: {data: Report; title: string}) {
  const [params, setParams] = useSearchParams();
  const [filter, setFilter] = useState("全部");
  const [part, setPart] = useState<number>();
  const [when, setWhen] = useState<number>();
  const root = useRef<HTMLElement>(null);
  const row = data.rows.find(x=>x.id===params.get("detail")) ?? data.rows[0];
  const current = params.get("angle") ?? "";
  const angle = row.shots.includes(current) ? current : row.show;
  const shot = data.shots[angle];
  const seg = part && row.parts.includes(part) ? data.parts[part-1] : undefined;
  function select(next: Fact, shotKey?: string) {
    const p = new URLSearchParams(params);
    p.set("detail",next.id); if (shotKey) p.set("angle",shotKey); else p.delete("angle");
    setPart(undefined);setWhen(undefined);setParams(p,{replace:true});
    root.current?.scrollIntoView({block:"start"});
  }
  const start=seg?.t??row.from, end=seg?.end??row.to;
  const signal=row.id==="signal" && !seg ? data.signal : undefined;
  const visible=data.rows.filter(x=>filter==="全部"||x.state===filter);
  return <article className="fd" ref={root}>
    <header className="fd-top"><div><small>1_资产库　/　原作还原度</small><h1>{title}</h1></div>
      <span>{data.parts.length} 段实机　·　{data.frames.toLocaleString()} 帧　·　{Object.keys(data.shots).length} 镜预演</span></header>
    <div className="fd-focus"><span data-state={row.state}>{row.state}</span><h2>{row.title}</h2><small>{row.owner}</small></div>
    <div className="fd-grid">
      <Clip key={row.id+"-"+part} path={data.original} start={start} end={end} at={signal? Math.ceil((when??row.at)*25-1e-7)/25+.001 : (seg?(start+end)/2:row.at)}
        href={"/episode-preview?path="+data.game+"&scene="+sourceKey(data.parts,part??row.parts[0])} label="游戏实录" zoomAt={signal?"27.5% 72%":undefined}>
        {signal && <div className="fd-ticks" aria-label="点选原帧">
          {signal.levels.map(p=><button key={p.t} aria-label={time(p.t)+" 亮度 "+p.levels[0]} title={time(p.t)+"　"+p.levels.join(" / ")}
            aria-pressed={Math.abs((when??row.at)-p.t)<.001} onClick={()=>setWhen(p.t)}><i style={{height:(p.levels[0]-56)/2}}/>{p.levels[0]}</button>)}
          <small>点数字看原帧 · 上砖明暗周期约 {signal.period/1000} 秒，其余三格中心值均为 {signal.levels[0].levels[1]}</small>
        </div>}
        <p>{row.source}</p>
      </Clip>
      <Clip key={angle} path={data.cut} start={shot.t} end={shot.end} at={(shot.t+shot.end)/2}
        href={goto(data.preview,angle)} zoomAt={signal && angle==="s37_st21"?"50% 52%":undefined} label={"改编预演　"+angle.toUpperCase().replace("_"," ")}>
        <div className="fd-angles">{row.shots.map(k=><button key={k} onClick={()=>select(row,k)} aria-pressed={k===angle}>{data.shots[k].group}</button>)}</div>
        <p>{row.screen}</p>
      </Clip>
    </div>
    <div className="fd-choice"><b>改编取舍</b><div>{row.decision}</div></div>
    <details><summary>核对机位、位置图与提示词　·　{shot.camera}　{shot.title}</summary>
      <div className="fd-grid"><div><img src={mediaUrl(shot.ref)} alt="拟上传位置图"/>
        <small>拟上传的位置图　·　<Link to={goto(data.preview,angle)+"&view=seedance"}>查看全部参考</Link></small></div>
        <div className="fd-script">{shot.prompt}</div></div>
      {signal && <p>能完整计数的机位　{Object.entries(signal.measured).map(([k,n])=>k.toUpperCase()+" "+n+" 格").join("　·　")}　／　提示词明确要求四块发光的有 {signal.contradictions.length} 镜。</p>}
    </details>
    <h3>细节清单</h3>
    <div className="fd-filters">{["全部","偏差","待核","改编","保留"].map(q=><button key={q} aria-pressed={filter===q}
      onClick={()=>{setFilter(q); const first=data.rows.find(x=>q===x.state); if (first&&q!==row.state) select(first);}}>
      {q}　{data.rows.filter(r=>r.state===q||q==="全部").length}</button>)}</div>
    <div className="fd-table">{visible.map(r=><button key={r.id} data-choice={r.id} aria-pressed={r.id===row.id} onClick={()=>select(r)}>
      <span data-state={r.state}>{r.state}</span><time>{time(r.at)}</time><b>{r.title}</b><small>{r.owner}　›</small>
    </button>)}</div>
    <details><summary>实机片段与触发记录　·　{row.parts.length} 段</summary>
      <p>只统计选段原帧。大范围变动包含移镜，零散变化包含消隐。数字仅供定位，不能证明还原。</p>
      {row.parts.map(n=>{const p=data.parts[n-1];return <p key={n}><button onClick={()=>{setPart(n);setWhen(undefined);root.current?.scrollIntoView();}}>
        {time(p.t)}　{p.title}</button>　{p.run} · {p.frames} 帧　局部 {p.local} 处　大范围 {p.wide} 次　零散 {p.scatter} 次<br/>
        {p.events.map((e,i)=><small key={i}>{time(e.t)}　{e.type} {e.code}　　 </small>)}</p>;})}
      {row.tests.map(n=><Link key={n} to={"/evals/dataset/TC-"+String(n).padStart(4,"0")}>TC-{String(n).padStart(4,"0")}　</Link>)}
    </details>
    <details><summary>独立审查原件　·　先看实机，再对照每镜抽帧</summary>
      <p>审查者使用抽帧。原始意见保留在下面，最终取舍见上方清单。此处为静音对照，完整声音请打开对应时间轴。</p>
      {data.reviews.map((v,i)=><div key={i}><h3>{i?"对照预演":"原作观察"}</h3><div className="fd-script">{v.text}</div></div>)}
    </details>
  </article>;
}

function sourceKey(parts: Part[], index: number) {
  const item=parts[index-1];
  return item.chapter+"&shot="+item.shot;
}
