import { useEffect, useRef, useState } from "react";
import { fetchFile, mediaUrl } from "../api";
import type { BoardReview } from "../lib/seriesShots";
import { safePath } from "../lib/sceneShots";
import "./SceneStoryboard.css";

type Frame = {title:string; image:string; startFrame:number; endFrame:number; referenceUse:string};
type Panel = { chapter:string; shot:string; title:string; image:string; t:number; end:number; detail:string; frames?:Frame[] };
type Cut = { part:string; video:string; sha256:string; duration:number; items:Panel[];
  storyboardSchema?:string; fps?:number; seedance?:{cutSha256:string;groups:{id:string;seconds:number;shots:{item:number}[]}[]} };
type Props = {
  episode:string; scene:string; part:string; binding:BoardReview; version?:string;
  shots:{id:string;title:string}[]; locate:(id:string)=>void;
};

export function validBoard(cut:Cut, root:string, props:Pick<Props,"episode"|"scene"|"part"|"binding">) {
  if (cut.storyboardSchema!==undefined || cut.seedance) {
    const fps=cut.fps??0, groups=cut.seedance?.groups;
    if (cut.storyboardSchema!=="seedance-storyboard/v1" || cut.seedance?.cutSha256!==cut.sha256 ||
      !Number.isInteger(fps) || fps<=0 || !Array.isArray(groups) || !Array.isArray(cut.items) ||
      groups.length!==cut.items.length || !cut.items.every((p,i)=>{
        const g=groups[i], frames=p.frames;
        return g.id===props.part+"_"+props.scene+"_"+p.shot && g.seconds===p.end-p.t &&
          g.shots.length===1 && g.shots[0].item===i+1 && Array.isArray(frames) && frames.length>0 &&
          frames.every((f,j)=>f.startFrame===(j?frames[j-1].endFrame:p.t*fps) && f.endFrame>f.startFrame &&
            f.referenceUse==="preview-only" && safePath(f.image,props.episode) && /\.(png|jpe?g|webp)$/i.test(f.image)) &&
          frames[frames.length-1].endFrame===p.end*fps;
      })) return false;
  }
  return cut.part===props.part && cut.sha256===props.binding.sha256 && /^[a-f0-9]{64}$/.test(cut.sha256)
    && safePath(cut.video,root) && /\.mp4$/i.test(cut.video) && Number.isFinite(cut.duration)
    && Array.isArray(cut.items) && cut.items.length>0 && cut.items.every((p,i,items)=>
      p.chapter===props.scene && p.shot==="st"+(i+1) && typeof p.title==="string" && typeof p.detail==="string"
      && safePath(p.image,props.episode) && /\.(png|jpe?g|webp)$/i.test(p.image)
      && p.t===(i?items[i-1].end:0) && p.end>p.t && Number.isFinite(p.end))
    && cut.items[cut.items.length-1].end===cut.duration;
}

export function SceneStoryboard({episode,scene,part,binding,version,shots,locate}:Props) {
  const [cut,setCut]=useState<Cut>();
  const [failed,fail]=useState(false);
  const [at,select]=useState(0);
  const player=useRef<HTMLVideoElement>(null);
  useEffect(()=>{
    let live=true;
    async function load(){
      if (!/^[a-zA-Z0-9_-]+$/.test(binding.folder)) throw Error();
      const root=episode+"/previews/"+binding.folder;
      const doc:Cut=JSON.parse((await fetchFile(root+"/preview.json")).content);
      if (!validBoard(doc,root,{episode,scene,part,binding})) throw Error();
      if (live) setCut(doc);
    }
    load().catch(()=>{if(live)fail(true);});
    return ()=>{live=false;};
  },[episode,scene,part,binding]);
  if (failed || !cut) return <p className="ss-storyboard" role="status">{failed?"故事板不可用或版本已变更，请重新核对。":"正在加载故事板…"}</p>;
  const panels=cut.items.flatMap(p=>cut.storyboardSchema && p.frames ? p.frames.map(f=>({
    ...p,image:f.image,t:f.startFrame/cut.fps!,end:f.endFrame/cut.fps!,title:f.title
  })):[p]);
  const current=panels[at];
  const matched=!!version && binding.inputVersion===version;
  const links=!matched ? [] : cut.storyboardSchema ? [{shot:current.shot,note:"本镜输入"}] : binding.links?.[current.shot]??[];
  function sync(){
    const t=player.current?.currentTime ?? 0;
    // Media timestamps are rounded to microseconds at fractional frame boundaries.
    const next=panels.findIndex(p=>t+0.000001<p.end);
    select(next<0?panels.length-1:next);
  }
  return <section className="ss-storyboard" tabIndex={-1} aria-label="本场故事板">
    <header><h2>有声故事板　{cut.duration} 秒 · {cut.items.length} 镜</h2>
      <span>{cut.storyboardSchema ? panels.length+" 个动作画面 · 每镜连续拍摄，分别生成一次" : "仅供审看　下方保留原版 "+shots.length+" 镜 Seedance 输入"}</span></header>
    <div className="ss-board-layout">
      <video ref={player} controls playsInline preload="metadata" aria-label="故事板连续播放"
        src={mediaUrl(cut.video,parseInt(cut.sha256.slice(0,12),16))} poster={mediaUrl(cut.items[0].image)}
        onTimeUpdate={sync} onSeeked={sync} onError={()=>fail(true)}
        onLoadedMetadata={e=>{if(Math.abs(e.currentTarget.duration-cut.duration)>.1)fail(true);}}/>
      <div className="ss-board-panels">{panels.map((p,i)=>
        <button key={p.t} type="button" aria-pressed={i===at} title={p.detail}
          onClick={()=>{if(player.current)player.current.currentTime=p.t+Math.min(.012,(p.end-p.t)/2); select(i);}}>
          <img src={mediaUrl(p.image)} alt=""/><span>{cut.storyboardSchema?p.shot.toUpperCase():i+1}　{p.title}</span>
        </button>)}</div>
    </div>
    <footer>
      <div><strong>故事板 {current.shot.toUpperCase()} · {current.title}</strong><p>{current.detail}</p></div>
      {!matched ? <span>输入版本已变更，镜头对照待复核</span> : links.length===0 ?
        <span>暂无对应输入</span> : links.map(link=>{
          const dest=shots.find(s=>s.id===link.shot);
          return dest && <button key={dest.id} type="button" onClick={()=>{player.current?.pause();locate(dest.id);}}>
            {link.note} · {cut.storyboardSchema?"":"原输入 "}{dest.id.toUpperCase()} {dest.title} ↓</button>;
        })}
    </footer>
  </section>;
}
