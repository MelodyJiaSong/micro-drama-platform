import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { mediaUrl } from "../api";
import { creditText, generationTime, seconds, shotUsage, takeUsage, versionName, type originalTakes } from "../lib/shotUsage";
import { assetUrl, cutMedia, filmHref, pauseSceneMedia, type Backdrop, type CutShot, type Input,
  type SceneSheet, type ShotIndex, type Take } from "../lib/sceneShots";

const names = { image: "图片", audio: "音频", video: "视频" };
const fileLink = (path: string) => "/file/" + encodeURIComponent(path);
function takeName(t: Take): string {
  return generationTime(t)+" · "+creditText(t.credits)+"　"+t.recorded.slice(0,10)+" · "+t.submit.slice(0,8);
}
function firstFrame(t: Take) {
  return t.rawPoster && t.rawPosterSha ? assetUrl(t.rawPoster,t.rawPosterSha) : undefined;
}

type Originals = ReturnType<typeof originalTakes>;
function OriginalList({ originals, take, onChoose }: {
  originals: Originals; take: Take; onChoose: (id:string) => void;
}) {
  const rail = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const list=rail.current;
    const active=list?.querySelector<HTMLElement>('[aria-pressed="true"]');
    if (!list || !active) return;
    // Keep the chosen card visible on deep links without moving the page.
    const reveal = () => {
      const bounds=list.getBoundingClientRect();
      const item=active.getBoundingClientRect();
      if (item.top<bounds.top || item.bottom>bounds.bottom) {
        list.scrollTop += item.top-bounds.top-(bounds.height-item.height)/2;
      }
      if (item.left<bounds.left || item.right>bounds.right) {
        list.scrollLeft += item.left-bounds.left-(bounds.width-item.width)/2;
      }
    };
    reveal();
    if (typeof ResizeObserver === "undefined") return;
    const observer=new ResizeObserver(reveal);
    observer.observe(list);
    return () => observer.disconnect();
  },[take.id]);
  return <div className="ss-original-list" ref={rail} aria-label="选择原始视频" role="group">
    <div className="ss-versions">
      {originals.all.map(t => <button key={t.submit} data-take={t.id}
        data-adopted={originals.used.has(t.submit)} title={takeName(t)} aria-pressed={t.id===take.id} onClick={() => onChoose(t.id)}>
        {t.rawPoster && <img alt="" loading="lazy" src={firstFrame(t)}/>}
        <span>
          <strong className={originals.used.has(t.submit)?"ss-used":undefined}>{versionName(t,originals)}</strong>
          <span>{generationTime(t)} · {creditText(t.credits)}</span>
          <small>{t.recorded.slice(0,10)}</small>
        </span>
      </button>)}
    </div>
  </div>;
}

export function Reference({ input, close, children, planned=false }: {
  input: Omit<Input,"sha"> & {sha?:string}; close: () => void; children?: React.ReactNode; planned?:boolean;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const src = input.sha ? assetUrl(input.snapshot,input.sha) : mediaUrl(input.snapshot);
  const [zoom, setZoom] = useState(false);
  useEffect(() => {
    const node=dialog.current!;
    pauseSceneMedia(node);
    node.showModal();
    return () => node.close();
  }, []);
  return <dialog ref={dialog} data-page-lifetime="transient" className="ss-modal" aria-label={input.tag+" 参考原件"} onCancel={close}
    onClick={e => { if (e.target===dialog.current) close(); }}>
    <div>
      <div className="ss-line"><h3>{input.tag}　{input.name}</h3>
        <div className="ss-tools">
          {input.kind==="image" && <button onClick={() => setZoom(!zoom)}>{zoom?"适应窗口":"原始大小"}</button>}
          <a href={src} download={input.path.split("/").at(-1)}>下载原件</a>
          <button onClick={close}>关闭</button>
        </div>
      </div>
      <div className={"ss-large"+(zoom?" ss-zoom":"")}>
        {input.kind==="image" ? <img src={src} alt={input.name} onClick={() => setZoom(!zoom)} /> :
        input.kind==="video" ? <video src={src} playsInline controls /> : <audio src={src} controls/>}
      </div>
      <p>{input.role}</p>
      {children}
      <small>{planned ? "参考路径" : "提交时路径"}</small><code>{input.path}</code>
      {input.archive && <><small>同一文件的历史备份</small><code>{input.archive}</code></>}
      {!planned && <><small>SHA-256</small><code>{input.sha}</code></>}
    </div>
  </dialog>;
}

function Materials({ take, shot }: { take: Take; shot: Pick<CutShot,'id'> }) {
  const [active,show] = useState<Input>();
  const [copied,setCopied] = useState("");
  useEffect(() => { setCopied(""); show(undefined); }, [take.id]);
  const snippet = take.sections?.[shot.id];
  async function copy() {
    try { await navigator.clipboard.writeText(take.text); setCopied("已复制"); }
    catch { setCopied("请选中文字后复制"); }
  }
  function tagged(text: string) {
    return text.split(/(@(?:图片|音频|视频)\d+)/g).map((part,i) => {
      const input=take.refs.find(r => r.tag===part);
      return input ? <button key={i} className="ss-tag" onClick={() => show(input)} title={input.name}>{part}</button> : part;
    });
  }
  return <div className="ss-materials">
    <details aria-label="生成提示词">
      <summary>Prompt · 生成提示词 <small>{take.text.length} 字</small></summary>
      <div className="ss-line"><h4>{shot.id.toUpperCase()} · 生成提示词</h4>
        <div className="ss-tools"><Link to={fileLink(take.promptPath)} target="_blank" rel="noreferrer">原文件 ↗</Link>
          <button onClick={() => void copy()}>{copied || "复制全文"}</button></div>
      </div>
      <p className="ss-muted">以下为所选原片的完整提示词。点击 @ 标签可看参考原件。</p>
      {snippet && <aside><b>{shot.id.toUpperCase()} 对应段落</b><div>{tagged(snippet)}</div></aside>}
      <div className="ss-prompt" tabIndex={0}>{tagged(take.text)}</div>
      <details><summary>提交编号与提示词指纹</summary><code>{take.submit}</code><code>{take.promptSha}</code></details>
    </details>
    <details aria-label="参考输入">
      <summary>Reference · 参考输入 <small>
        {(["image","video","audio"] as const).map(kind => {
          const count=take.refs.filter(i => i.kind===kind).length;
          return count ? <span key={kind}> {names[kind]} {count}　</span> : null;
        })}</small></summary>
      <p className="ss-muted">按送入顺序排列。点击原件可放大、播放或下载，查看提交路径与文件指纹。</p>
      <div className="ss-refs">{take.refs.map(input =>
        <article key={input.tag}>
          <button onClick={() => show(input)} aria-label={"查看 "+input.tag+" "+input.name}>
            {input.kind==="image" ?
              <img loading="lazy" src={assetUrl(input.thumb??input.snapshot,input.sha)} alt={input.name} /> :
              <span className="ss-av">{input.kind==="video"?"▶ 视频":"♪ 音频"}</span>}
            <span><b>{input.tag}</b> {input.name}</span>
          </button>
          <p>{input.role}</p>
          {input.kind==="audio" && <audio controls preload="none" src={assetUrl(input.snapshot,input.sha)} aria-label={input.name}/>}
          {input.kind==="video" && <video controls playsInline preload="none" src={assetUrl(input.snapshot,input.sha)} aria-label={input.name}/>}
          {input.archive && <small>已按指纹找回历史原件</small>}
        </article>)}</div>
    </details>
    {active && <Reference input={active} close={() => show(undefined)} />}
  </div>;
}

export function Backdrops({data,onJump}: {data:SceneSheet; onJump:(id:string)=>void}) {
  const [active, show] = useState<Backdrop>();
  const [expanded, expand] = useState(false);
  const source = (bg:Backdrop) => data.takes[bg.take].refs[bg.ref];
  const many = data.backgrounds.length>4;
  return <section className="ss-background" tabIndex={-1} aria-label="本场共用背景">
    <div className="ss-line"><h2>本场背景</h2>
      {many ? <button onClick={() => expand(!expanded)} aria-expanded={expanded}>{expanded?"收起":"全部 "+data.backgrounds.length+" 张"}</button>
        : <small>{data.backgrounds.length} 张</small>}</div>
    <div className="ss-bggrid">{data.backgrounds.slice(0,expanded?undefined:4).map(bg => {
      const r=source(bg);
      return <button key={r.sha} onClick={() => show(bg)} title={bg.name+" · "+bg.shots.map(s => s.toUpperCase()).join("、")}>
        <img alt="" loading="lazy" src={assetUrl(r.thumb??r.snapshot,r.sha)}/>
        <span>{bg.name}</span>
      </button>;
    })}</div>
    {active && <Reference input={source(active)} close={() => show(undefined)}>
      <div className="ss-links">用到此背景的镜头
        {active.shots.map(st => <button key={st} onClick={() => {show(undefined);onJump(st);}}>{st.toUpperCase()}</button>)}
      </div>
    </Reference>}
  </section>;
}

export function OriginalPanel({ shot, take, originals, onChoose, player, pending }: {
  shot: Pick<CutShot,"id"|"used">; take: Take; originals: Originals; onChoose:(id:string)=>void;
  player?: React.RefObject<HTMLVideoElement>; pending?: string;
}) {
  const fallback=useRef<HTMLVideoElement>(null);
  const raw=player ?? fallback;
  const used=originals.used.has(take.submit);
  const box=useRef<HTMLDivElement>(null);
  const [near,setNear] = useState(typeof IntersectionObserver === "undefined");
  const [error,setError] = useState("");
  const files=originals.all;
  const current=files.findIndex(t=>t.submit===take.submit);
  const url=assetUrl(take.video,take.videoSha);
  useEffect(() => {
    if (!box.current || near) return;
    const observer = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) {setNear(true); observer.disconnect();}
    },{rootMargin:"220px"});
    observer.observe(box.current);
    return () => observer.disconnect();
  },[near]);
  async function playOriginal() {
    const video = raw.current;
    if (!video) return;
    video.currentTime=0;
    try { await video.play(); }
    catch {
      if (video === raw.current && video.paused) setError("请点击播放器播放，或下载原片查看。");
    }
  }
  useEffect(()=>setError(""),[take.id]);
  return <div ref={box}>
    <div className="ss-originals">
      <section className="ss-half ss-raw" aria-label="完整原片">
        <div className="ss-line ss-origin">
          <h4>{versionName(take,originals)}</h4>
          <div className="ss-source-switch">
            {files.length>1 && <button aria-label="上一条原片" disabled={current<=0}
              onClick={()=>onChoose(files[current-1].id)}>‹</button>}
            {files.length>1 && <button aria-label="下一条原片" disabled={current>=files.length-1}
              onClick={()=>onChoose(files[current+1].id)}>›</button>}
          </div>
        </div>
        <video key={take.submit} ref={raw} controls playsInline aria-label="Seedance 原始视频"
          data-take={take.id} src={url} poster={firstFrame(take)} preload={near?"metadata":"none"}
          onError={() => setError("原片加载失败，可以切换版本或下载原件。")}/>
        <div className="ss-line ss-original-actions">
          <button onClick={() => void playOriginal()}>从头播放</button>
          <span title={takeName(take)}>{generationTime(take)} · {creditText(take.credits)}</span>
          <a href={url} download={take.video.split("/").at(-1)}>下载原片</a>
        </div>
        <div className="ss-origin-meta">
          <span>{take.recorded.slice(0,10)} · {take.model} · {take.width}×{take.height}</span>
          <span>未剪辑 · {used ? "本镜采用" : pending ?? "未剪入本镜"}</span>
        </div>
      </section>
      <OriginalList originals={originals} take={take} onChoose={onChoose}/>
    </div>
    {error && <p role="alert" className="ss-error">{error}</p>}
    <Materials take={take} shot={shot}/>
  </div>;
}

export function ShotSources({ index, data, shot, take, originals, onChoose, onJump }: {
  index: ShotIndex; data: SceneSheet; shot: CutShot; take: Take; originals: Originals;
  onChoose: (take:string) => void; onJump: (shot:string,submission:string) => void;
}) {
  const raw=useRef<HTMLVideoElement>(null);
  const cut=useRef<HTMLVideoElement>(null);
  const box=useRef<HTMLDivElement>(null);
  const [near,setNear] = useState(typeof IntersectionObserver === "undefined");
  const [error,setError] = useState("");
  const [compare,setCompare] = useState(false);
  const [speed,setSpeed] = useState(1);
  const [frame,setFrame] = useState(0);
  const [version,change] = useState(shot.previews.length-1);
  const board=shot.previews[version];
  const usage = shotUsage(shot,data.takes,index.fps);
  const shared = takeUsage(data,take,index.fps);
  const spans=shot.spans.filter(s => s.take===take.id);
  const used=spans.length>0;
  useEffect(() => {
    if (!box.current || near) return;
    const observer = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) {setNear(true); observer.disconnect();}
    },{rootMargin:"220px"});
    observer.observe(box.current);
    return () => observer.disconnect();
  },[near]);
  function step(change: number) {
    const video = cut.current;
    if (!video) return;
    video.pause();
    const n = Math.max(0, Math.min(shot.end-shot.start-1,Math.floor(video.currentTime*index.fps+0.01)+change));
    video.currentTime=(n+0.2)/index.fps;
  }
  function cue(time: number,at: number) {
    if (!raw.current || !cut.current) return;
    raw.current.pause(); cut.current.pause();
    raw.current.currentTime=time;
    cut.current.currentTime=(at-shot.start)/index.fps;
  }
  useEffect(() => { setError(""); },[take.id,version]);
  return <div className="ss-body" ref={box}>
    <OriginalPanel shot={shot} take={take} originals={originals} onChoose={onChoose} player={raw}/>
    {error && <p role="alert" className="ss-error">{error}</p>}
    <details className="ss-cut-review" onToggle={e => {
      setCompare(e.currentTarget.open);
      if (!e.currentTarget.open) {setFrame(0); setSpeed(1);}
    }}>
      <summary>预览与正片对照 <small>本镜采用 {usage.used} 条原片 · 正片 {seconds(usage.after)}</small></summary>
      {compare && <>
    {shot.detail && <p className="ss-desc">{shot.detail}</p>}
    <div className="ss-players">
      <section className="ss-half">
        <div className="ss-line"><h4>预览视频</h4>
          {shot.previews.length===1 ? <small>{board.label}</small> :
          <select aria-label="选择预览版本" value={version} onChange={e => change(Number(e.target.value))}>
            {shot.previews.map((b,i) => <option key={b.sha} value={i}>{b.label}</option>)}
          </select>}
        </div>
        <video key={board.sha} controls playsInline aria-label="预览视频" src={assetUrl(board.clip,board.sha)}
          poster={assetUrl(board.poster,board.sha)} preload={near?"metadata":"none"}
          onError={() => setError("预览视频加载失败，请检查分镜原件。")}/>
        <div className="ss-line ss-transport">
          <a href={assetUrl(board.clip,board.sha)} download={shot.scene+"_"+shot.id+"_preview.mp4"}>下载预览</a>
          <small>预览 {seconds((board.end-board.start)/index.fps)}</small>
        </div>
      </section>
      <section className="ss-half">
        <div className="ss-line"><h4>正片视频</h4>
          <Link to={filmHref(index,data.id,shot.id)}>在正片中看 ↗</Link></div>
        <video ref={cut} controls playsInline aria-label="正片视频" src={cutMedia(index,shot.clip)}
          poster={cutMedia(index,shot.poster)} preload={near?"metadata":"none"}
          onError={() => setError("本镜剪入版加载失败，可在正片中核对。")}
          onTimeUpdate={e => setFrame(Math.min(shot.end-shot.start-1,Math.floor(e.currentTarget.currentTime*index.fps)))}/>
        <div className="ss-line ss-transport">
          <span>{frame+1} / {shot.end-shot.start} 帧</span>
          <div className="ss-tools">
            <button aria-label="上帧" onClick={() => step(-1)}>‹</button><button aria-label="下帧" onClick={() => step(1)}>›</button>
            <select value={speed} aria-label="正片播放速度" onChange={e => {
              setSpeed(Number(e.target.value));
              if (cut.current) cut.current.playbackRate=Number(e.target.value);
            }}>{[.25,.5,1,1.5].map(x=><option key={x} value={x}>{x}×</option>)}</select>
          </div>
        </div>
      </section>
    </div>
    <div className="ss-usage" aria-label="生成与剪辑明细">
      <table aria-label="剪入来源和时长">
        <thead><tr><th>剪入来源</th><th>剪前 · Seedance</th><th>原片扣费</th><th>原片取用区间（秒）</th><th>剪后 · 本镜</th></tr></thead>
        <tbody>{usage.parts.map(p => <tr key={p.take.id} className={p.take.id===take.id?"ss-playing":undefined}>
          <td><button title={takeName(p.take)} aria-pressed={p.take.id===take.id} onClick={() => onChoose(p.take.id)}>
            {versionName(p.take,originals)}</button></td>
          <td>{generationTime(p.take)}</td>
          <td>{creditText(p.take.credits)}</td>
          <td>{p.ranges.map((r,i) => <span key={i}>{r.start.toFixed(2)}–{r.end.toFixed(2)}</span>)}
            {p.retimed && <small>剪辑时已调整时长</small>}</td>
          <td>{p.layer ? "不另计时" : seconds(p.after)}</td>
        </tr>)}</tbody>
      </table>
    </div>
    <div className="ss-takeinfo">
      <div className="ss-links">
        {!used && <strong>未剪入本镜</strong>}
        {spans.map(s => <button key={s.at} onClick={() => cue(s.time,s.at)}>
          {s.layer?"定位"+s.layer+"素材":"定位剪入点"} {s.time.toFixed(2)}s</button>)}
      </div>
      {(shared.cuts.length>1 || (!used && shared.cuts.length>0)) && <div className="ss-links ss-shared">
        <span>这条原片在全场 {shared.cuts.length} 镜共剪入 <b>{seconds(shared.after)}</b>，积分只计一次。</span>
        {shared.cuts.map(c => <button key={c.id} aria-pressed={c.id===shot.id}
          onClick={() => onJump(c.id,take.submit)}>{c.id.toUpperCase()} · {seconds(c.frames/index.fps)}</button>)}
      </div>}
    </div>
    {shot.subtitle && <p className="ss-dialogue">{shot.subtitle}</p>}
    {shot.notes.length>0 && <p className="ss-muted">{shot.notes.join(" ")}</p>}
      </>}
    </details>
  </div>;
}
