import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { mediaUrl } from "../api";
import { assetUrl, type Take } from "../lib/sceneShots";
import { cutFrames, type BoardSegment, type CutSegment, type EditionSheet, type SeriesShot } from "../lib/seriesShots";
import { type originalTakes, seconds } from "../lib/shotUsage";
import { OriginalPanel, Reference } from "./ShotSources";

type Segment = BoardSegment | CutSegment;

// This player is only for comparison. The original above always plays the entire submission.
function Excerpt({ data, segment, title }: { data:EditionSheet; segment:Segment; title:string }) {
  const current=useRef<HTMLMediaElement|null>(null);
  const media=data.media[segment.media];
  const board="scene" in segment;
  const start=segment.start/(board?1:data.fps);
  const end=segment.end/(board?1:data.fps);
  const [at,seek]=useState(start);
  const [playing,play]=useState(false);
  const [error,fail]=useState(false);
  const frame=board ? segment.frames?.filter(f=>f.t<=at).at(-1) : undefined;
  const poster=assetUrl(frame?.image ?? segment.image,media.sha);
  const query=new URLSearchParams({path:media.path, scene:segment.sourceScene ?? (board?segment.scene:data.id),
    shot:segment.sourceShot ?? segment.shot, v:media.sha.slice(0,12)});
  if (media.audio) query.set("audio","1");
  function go(time:number) {
    if (!current.current) return;
    current.current.currentTime=Math.max(start,Math.min(time,end-1/data.fps));
    seek(current.current.currentTime);
  }
  function toggle() {
    const el=current.current;
    if (!el) return;
    if (!el.paused) {el.pause(); return;}
    if (el.currentTime<start-.015 || el.currentTime>=end-.045) go(start);
    void el.play().catch(e=>{ if (e.name!=="AbortError") fail(true); });
  }
  useEffect(()=>{
    if (!playing) return;
    let request:number;
    function update() {
      const el=current.current;
      if (!el) return;
      if (el.currentTime>=end-.01) {
        el.pause();
        go(end);
        return;
      }
      seek(Math.max(start,el.currentTime));
      request=requestAnimationFrame(update);
    }
    request=requestAnimationFrame(update);
    return ()=>cancelAnimationFrame(request);
  },[playing,start,end,data.fps]);
  const source={
    src:assetUrl(media.video ?? media.audio!,media.sha)+"#t="+start+","+end, preload:"metadata",
    onLoadedMetadata:()=>go(start), onPlay:()=>play(true), onPause:()=>play(false),
    onError:()=>fail(true), "aria-label":title,
  };
  return <section className="ss-half ss-excerpt" data-start={start} data-end={end}>
    <div className="ss-line"><h4>{title}</h4><Link to={"/episode-preview?"+query}>查看全片 ↗</Link></div>
    {media.video ? <video {...source} ref={node=>{ current.current=node; }} poster={poster} playsInline onClick={toggle}/> :
      <><button className="ss-still" aria-label={"播放或暂停"+title} onClick={toggle}>
        <img src={poster} alt="当前分镜画面"/></button>
        <audio {...source} ref={node=>{ current.current=node; }}/></>}
    <div className="ss-tools ss-seek">
      <button onClick={toggle} aria-label={(playing?"暂停":"播放")+title}>{playing?"暂停":"播放"}</button>
      <input type="range" min={0} max={end-start} step="any" value={Math.max(0,Math.min(end-start,at-start))}
        aria-label={title+"进度"} onChange={e=>go(start+Number(e.target.value))}/>
      <small>{seconds(end-start)}</small>
    </div>
    {error && <p role="alert" className="ss-error">片段未能播放，请打开全片核对。</p>}
  </section>;
}

function Draft({ shot }: { shot:SeriesShot }) {
  const [ref,show]=useState<NonNullable<SeriesShot["references"]>[number]>();
  return <div className="ss-materials">
    {shot.draft ? <details><summary>Prompt · 本版提示词草稿 <small>尚未提交</small></summary>
      <div className="ss-prompt">{shot.draft}</div></details> :
      <p className="ss-muted">暂无已提交的 Prompt 和参考输入。</p>}
    {shot.references?.length ? <details><summary>分镜参考 <small>{shot.references.length} 张</small></summary>
      <div className="ss-refs">{shot.references.map((r,i)=><article key={i}>
        <button onClick={()=>show(r)}><img loading="lazy" src={mediaUrl(r.path)} alt=""/>
          <span>{r.name}</span></button><p>{r.role}</p></article>)}</div>
      {ref && <Reference planned input={{...ref,snapshot:ref.path,kind:"image",tag:"分镜参考"}} close={()=>show(undefined)}/>}
    </details> : null}
  </div>;
}

export function SeriesSources({ data, shot, take, originals, onChoose, unified }: {
  unified?:boolean; data:EditionSheet; shot:SeriesShot; take?:Take; originals:ReturnType<typeof originalTakes>; onChoose:(id:string)=>void;
}) {
  const [compare,expand]=useState(false);
  const after=cutFrames(shot)/data.fps;
  const players=<>
    {shot.detail && <p className="ss-desc">{shot.detail}</p>}
    {(shot.board || shot.clips.length>0) && <div className="ss-players ss-segments">
      {shot.board && <Excerpt segment={shot.board} data={data} title="分镜预览"/>}
      {shot.clips.map((c,i)=><Excerpt key={i} segment={c} data={data}
        title={shot.clips.length>1?"正片片段 "+(i+1):"正片片段"}/>)}
    </div>}
    {shot.subtitle && <p className="ss-dialogue">{shot.subtitle}</p>}
  </>;
  return <div className="ss-body">
    {take ? <>
      <OriginalPanel shot={shot} take={take} originals={originals} onChoose={onChoose}
        pending={!data.reviewed?"尚未剪辑":undefined}/>
      {!unified && shot.draft && <Draft shot={shot}/>}
      <details className="ss-cut-review" onToggle={e=>expand(e.currentTarget.open)}>
        <summary>{after ? "预览与正片对照" : shot.board ? "分镜预览" : "本版分镜说明"}
          <small>{after ? "正片 "+seconds(after) : data.reviewed?"本版未剪入":"尚未剪辑"}</small>
        </summary>
        {compare && players}
      </details>
    </> : <>{players}{!unified && <Draft shot={shot}/>}</>}
  </div>;
}

export function SeriesInfo({ data, onJump }: { data:EditionSheet; onJump:(id:string)=>void }) {
  const [expanded,toggle]=useState(false);
  const [active,show]=useState<EditionSheet["backgrounds"][number]>();
  const key=["scene-review",data.episode,data.part,data.id,data.revision,data.edition].join("/");
  const [checks,mark]=useState(()=>{
    try {return new Set<number>(JSON.parse(localStorage.getItem(key) || "[]"));}
    catch {return new Set<number>();}
  });
  function change(i:number) {
    const next=new Set(checks);
    if (next.has(i)) next.delete(i); else next.add(i);
    mark(next);
    try {localStorage.setItem(key,JSON.stringify([...next]));} catch { /* session-only marks */ }
  }
  return <>
    <section className="ss-background" tabIndex={-1}>
      <div className="ss-line"><h2>本场背景</h2>
        {data.backgrounds.length>4 && <button onClick={()=>toggle(!expanded)}>
          {expanded?"收起":"全部 "+data.backgrounds.length+" 张"}</button>}
      </div>
      <div className="ss-bggrid">{data.backgrounds.slice(0,expanded?undefined:4).map((b,i)=>
        <button key={i} onClick={()=>show(b)} title={b.name}>
          <img src={mediaUrl(b.image)} loading="lazy" alt=""/><span>{b.name}</span>
        </button>)}</div>
      {active && <Reference planned input={{tag:"本场背景",name:active.name,kind:"image",snapshot:active.image,
        path:active.image,role:""}} close={()=>show(undefined)}>
        <div className="ss-links">对应镜头 {active.shots.map(id=><button key={id} onClick={()=>{
          show(undefined);onJump(id);
        }}>{id.toUpperCase()}</button>)}</div>
      </Reference>}
    </section>
    <section className="ss-check" tabIndex={-1}>
      <div className="ss-line"><h2>连续性检查</h2><small>{checks.size} / {data.checks.length} 已标记</small></div>
      <ul className="ss-checks">{data.checks.map((check,i)=><li key={i}>
        <label className="ss-tick"><input type="checkbox" checked={checks.has(i)} onChange={()=>change(i)}/>{check}</label>
      </li>)}</ul>
    </section>
  </>;
}
