import { useEffect, useMemo, useRef, useState } from "react";
import { Link, Navigate, useSearchParams } from "react-router-dom";
import {
  filmHref, loadSceneSheet, loadShotIndex, pauseSceneMedia, snapshotRoot,
  type CutShot, type SceneMenu, type SceneSheet, type ShotIndex,
} from "../lib/sceneShots";
import { useFileChanges } from "../lib/fileEvents";
import { cutFrames, loadSeriesScene, selectEdition, type EditionSheet, type SeriesSheet } from "../lib/seriesShots";
import { mediaUrl } from "../api";
import { SeriesInfo, SeriesSources } from "./SeriesSources";
import { creditText, originalTakes, recordedAt, sceneUsage, seconds } from "../lib/shotUsage";
import { ShotHeading, VersionLegend } from "./ShotHeading";
import { SceneComparison } from "./SceneComparison";
import { Backdrops, ShotSources } from "./ShotSources";
import "./SceneShots.css";
import { SceneStoryboard } from "./SceneStoryboard";

// Only scroll the workspace pane. With the stacked sidebar, scrollIntoView
// can also scroll the hidden document and leave a blank strip at the bottom.
function scrollToSection(target?: HTMLElement | null) {
  if (!target) return;
  const pane = target.closest<HTMLElement>(".main-pane");
  if (!pane) { target.scrollIntoView?.({block:"start"}); return; }
  const inset = parseFloat(getComputedStyle(target).scrollMarginTop) || 0;
  pane.scrollTop += target.getBoundingClientRect().top - pane.getBoundingClientRect().top - inset;
}

function Failure({ message, retry }: { message: string; retry: () => void }) {
  return <div role="alert" className="ss-error">{message} <button onClick={retry}>重新读取</button></div>;
}

async function retryRead<T>(read:()=>Promise<T>):Promise<T> {
  try { return await read(); }
  catch (err) {
    if (!(err instanceof TypeError) && !/50[234]|网络|fetch/i.test(String(err))) throw err;
    await new Promise(resolve=>setTimeout(resolve,750));
    return read();
  }
}

function InputLink({episode,scene,part}:{episode:string;scene:string;part?:string}) {
  const [key,setKey]=useState("");
  useEffect(()=>{
    const ctrl=new AbortController();
    const seg=episode.split("/");
    const prefix=seg[1]+"/"+seg.at(-1)+"/";
    fetch("/api/seedance-inputs?index_only=true",{signal:ctrl.signal})
      .then(res=>res.json()).then(({scenes})=>{
        const id=[prefix+part+"_"+scene,prefix+scene].find(id=>scenes?.includes(id));
        if (!ctrl.signal.aborted) setKey(id||"");
      }).catch(()=>{});
    return ()=>ctrl.abort();
  },[episode,scene,part]);
  return key?<Link to={"/seedance-inputs?scene="+encodeURIComponent(key)}>角色包与 Seedance 输入 ↗</Link>:null;
}

type Inputs = {scene:string;part:string;version?:string;info:React.ReactNode;render:(id:string)=>React.ReactNode};
export function SceneShots({ path, inputs }: { path: string; inputs?:Inputs }) {
  const [params] = useSearchParams();
  const [index, setIndex] = useState<ShotIndex>();
  const [error, setError] = useState("");
  const [revision, refresh] = useState(0);
  const reload = () => refresh(n => n + 1);
  useFileChanges(index ? snapshotRoot(path) : null, paths => {
    if (paths.some(p => p === snapshotRoot(path) + "/index.json")) reload();
  });
  useEffect(() => {
    let active = true;
    setError("");
    retryRead(()=>loadShotIndex(path)).then(value => { if (active) setIndex(value); })
      .catch(e => { if (active) setError(String(e.message ?? e)); });
    return () => { active = false; };
  }, [path, revision]);
  const scene = inputs?.scene ?? params.get("scene") ?? index?.scenes[0].id;
  const entry = index?.scenes.find(s => s.id === scene);
  useEffect(() => {
    if (!entry || !index) return;
    const previous = document.title;
    document.title = [entry.id.toUpperCase(), entry.title, index.name, index.title].join(" · ");
    return () => { document.title = previous; };
  }, [entry,index]);
  if (error) return <div className="ss-page"><Failure message={error} retry={reload}/></div>;
  if (!index) return <p role="status">读取逐场核对目录…</p>;
  const part=inputs?.part ?? params.get("part") ?? undefined;
  if (index.numbering && !inputs && scene) {
    const [,drama,,episode]=path.split("/");
    const alias=index.aliases?.[part+"_"+scene] ?? index.aliases?.[scene];
    const old=alias && (!part || part===alias.part) ? alias : undefined;
    const q=new URLSearchParams({scene:drama+"/"+episode+"/"+(part ?? old?.part ?? episode)+"_"+(old?.scene ?? scene)});
    for (const name of ["edition","take","check","shot"]) {
      const value=params.get(name);
      if (value) q.set(name,name==="shot" && old ?
        (old.variants?.[params.get("edition") ?? ""] ?? old.shots)[value] ?? value : value);
    }
    return <Navigate replace to={"/seedance-inputs?"+q}/>;
  }
  if ((!entry || (part && part!==path.split("/").at(-1))) && scene && /^s[1-9]\d*$/.test(scene))
    return <SeriesPage inputs={inputs} key={path+"/"+part+"/"+scene} index={index} scene={scene} part={part}/>;
  if (!entry || (part && part !== path.split("/").at(-1))) return <div className="ss-page"><p className="ss-error" role="alert">未找到该场，请从左侧「逐场核对」选择场次。</p></div>;
  return <section className="ss-page" aria-label="逐场核对">
    <header className="ss-top">
      <div>
        <p>{index.name}　/　{index.title}　/　逐场核对</p>
        <h1><span>{entry.id.toUpperCase()}</span>{entry.title}</h1>
      </div>
      <div className="ss-meta">
        {!inputs && <InputLink episode={index.episode} scene={entry.id}/>}
        <span>Seedance 原始视频</span>
        <Link to={filmHref(index, entry.id)}>正片对照 · {index.version} ↗</Link>
      </div>
    </header>
    <SceneBody inputs={inputs} key={index.sha + entry.id} index={index} scene={entry}/>
  </section>;
}

function SceneBody({ index, scene, inputs }: { inputs?:Inputs; index: ShotIndex; scene: SceneMenu }) {
  const [data, setData] = useState<SceneSheet>();
  const [error, setError] = useState("");
  const [attempt, retry] = useState(0);
  useEffect(() => {
    let active = true;
    setError("");
    retryRead(()=>loadSceneSheet(index,scene.id)).then(value => { if (active) setData(value); })
      .catch(e => { if (active) setError(String(e.message ?? e)); });
    return () => { active = false; };
  }, [index,scene.id,attempt]);
  if (error) return <Failure message={error} retry={() => retry(n => n + 1)} />;
  if (!data) return <p role="status">读取 {scene.id.toUpperCase()} 镜头和原片…</p>;
  return <Review inputs={inputs} index={index} data={data}/>;
}

function SeriesPage({index,scene,part,inputs}:{inputs?:Inputs;index:ShotIndex; scene:string; part?:string}) {
  const [params,setParams]=useSearchParams();
  const [sheet,setSheet]=useState<SeriesSheet>();
  const [error,fail]=useState("");
  const [revision,reload]=useState(0);
  const edition=params.get("edition") ?? undefined;
  const root=snapshotRoot(index.episode);
  useFileChanges(root,paths=>{
    if (paths.some(p=>p===root+"/series.json" || p===root+"/local/"+part+"_"+scene+".json" || p===root+"/series/"+part+"_"+scene+".json")) reload(n=>n+1);
  });
  useEffect(()=>{
    let active=true;
    fail("");
    retryRead(()=>loadSeriesScene(index.episode,scene,part)).then(doc=>{
      if (active) setSheet(doc);
    }).catch(e=>{ if (active) fail(String(e.message ?? e)); });
    return ()=>{active=false;};
  },[index.episode,scene,part,revision]);
  const data=useMemo(()=>sheet && selectEdition(sheet,edition),[sheet,edition]);
  useEffect(()=>{
    if (!sheet) return;
    const old=document.title;
    document.title=[scene.toUpperCase(),sheet.title,sheet.name,sheet.partTitle].join(" · ");
    if (!part) setParams(q=>{ q.set("part",sheet.part);return q; },{replace:true});
    return ()=>{document.title=old;};
  },[sheet,scene,part,setParams]);
  function switchEdition(id:string) {
    setParams(q=>{
      if (!id || id===sheet?.variants[0].id) q.delete("edition"); else q.set("edition",id);
      for (const k of ["shot","take","check"]) q.delete(k);
      return q;
    });
  }
  if (error) return <div className="ss-page"><Failure message={error} retry={()=>reload(n=>n+1)}/></div>;
  if (!sheet) return <p role="status">读取 {scene.toUpperCase()} 的镜头与原片…</p>;
  if (!data) return <div className="ss-page"><Failure message="该场没有指定的版本。" retry={()=>switchEdition("")}/></div>;
  return <section className="ss-page" aria-label="逐场核对">
    <header className="ss-top">
      <div>
        <p>{data.name}　/　{data.partTitle}　/　逐场核对</p>
        <h1><span>{scene.toUpperCase()}</span>{data.title}</h1>
      </div>
      <div className="ss-meta">
        {!inputs && data.edition===sheet.variants[0].id && <InputLink episode={index.episode} scene={scene} part={sheet.part}/>}
        {sheet.variants.length>1 ? <label>核对版本　<select aria-label="核对版本" value={data.edition}
          onChange={e=>switchEdition(e.target.value)}>
          {sheet.variants.map(v=><option key={v.id} value={v.id}>{v.title}</option>)}
        </select></label> : <span>{sheet.variants[0].title}</span>}
      </div>
    </header>
    {inputs && data.edition!==sheet.variants[0].id && <p>历史版本，仅展示该版原片和分镜。<button onClick={()=>switchEdition("")}>返回主版查看完整输入</button></p>}
    <Review inputs={data.edition===sheet.variants[0].id ? inputs : undefined} key={data.revision+"/"+data.edition} index={index} data={data}/>
  </section>;
}

function ShotState({identity,used,available}:{identity:string;used:boolean;available:boolean}) {
  const [retake,setRetake]=useState(()=>localStorage.getItem(identity)==="1");
  return <div className="ss-state"><strong>{retake?"待重出":used?"已生成 · 已剪入":available?"已生成 · 待选":"待生成"}</strong>
    {available && <button title="仅在本浏览器保存，不提交生成" onClick={()=>{
      if (retake) localStorage.removeItem(identity); else localStorage.setItem(identity,"1");
      setRetake(!retake);
    }}>{retake?"取消重出标记":"标记重出"}</button>}</div>;
}

function Review({ index, data, inputs }: { inputs?:Inputs; index: ShotIndex; data: SceneSheet | EditionSheet }) {
  const board = inputs && data.schema===2 ? data.storyboardReview : undefined;
  const reviewed=data.schema===1 || data.reviewed;
  const duration=data.schema===1 ? data.shots.reduce((n,s)=>n+s.end-s.start,0)/index.fps
    : data.shots.reduce((n,s)=>n+cutFrames(s),0)/data.fps;
  const fps=data.schema===1 ? index.fps : data.fps;
  const [params, setParams] = useSearchParams();
  const selected = params.get("shot");
  const focus = data.shots.find(s => s.id === selected);
  const [open, setOpen] = useState(() => new Set([focus?.id ?? data.shots[0].id]));
  const [chosen,setChosen] = useState<Record<string,string>>({});
  const [search, query] = useState("");
  const text = search.trim().toLowerCase();
  const visible = data.shots.filter(s => (!text || (/^(st)?\d+$/.test(text)
    ? s.id === text.replace(/^(st)?/, "st")
    : [s.title,s.detail,s.subtitle, ...s.used,...s.other].join(" ").toLowerCase().includes(text))));
  const [jump, move] = useState(focus?.id);
  const totals = sceneUsage(data);
  const list = useRef<HTMLOListElement>(null);
  const all = visible.length>0 && visible.every(s => open.has(s.id));
  const targetTake = params.get("take");
  const urlTake = focus && targetTake && [...focus.used,...focus.other].includes(targetTake) ? targetTake : undefined;
  useEffect(() => {
    if (!focus) return;
    setOpen(prev => prev.has(focus.id) ? prev : new Set(prev).add(focus.id));
    if (urlTake) setChosen(prev => ({...prev,[focus.id]:urlTake}));
  }, [focus,urlTake]);
  useEffect(() => {
    if (!jump) return;
    const frame = requestAnimationFrame(() => {
      scrollToSection(list.current?.querySelector<HTMLElement>('[data-shot="'+jump+'"]'));
      move(undefined);
    });
    return () => cancelAnimationFrame(frame);
  }, [jump]);
  function locate(id: string, submission?: string) {
    const shot = data.shots.find(s=>s.id===id);
    const source = submission && shot && [...shot.used,...shot.other].find(k => data.takes[k].submit===submission);
    query("");
    setOpen(prev => new Set(prev).add(id));
    if (source) setChosen(prev => ({...prev,[id]:source}));
    move(id);
    setParams(q => {
      q.set("shot",id);
      q.delete("check");
      if (source) q.set("take",source); else q.delete("take");
      return q;
    },{replace:true});
  }
  function toggle(shot: Pick<CutShot,"id">) {
    const next=new Set(open);
    const closing=next.has(shot.id);
    if (closing) next.delete(shot.id); else next.add(shot.id);
    setOpen(next);
    if (!closing || selected===shot.id) {
      setParams(q => {
        if (closing) q.delete("shot"); else q.set("shot",shot.id);
        if (!closing && chosen[shot.id]) q.set("take",chosen[shot.id]); else q.delete("take");
        return q;
      },{replace:true});
    }
  }
  function choose(shot: Pick<CutShot,"id">,take: string) {
    setChosen(old => ({...old,[shot.id]:take}));
    setParams(q => {q.set("shot",shot.id);q.set("take",take);return q;},{replace:true});
  }
  function jumpToSection(selector: string) {
    const target = list.current?.closest(".ss-work")?.querySelector<HTMLElement>(selector);
    scrollToSection(target);
    target?.focus?.({preventScroll:true});
  }
  const ledger = totals.total>0 && <details className="ss-count-help">
        <summary>查看本场全部原片</summary>
        <p>本场可查看 {totals.total} 条原片{reviewed && <>，剪入 {totals.used} 条</>}。按提交编号去重，共 {creditText(totals.credits)}
          {reviewed && <>，本版未用 {creditText(totals.unusedCredits)}</>}。</p>
        <p>每镜只计专为本镜扣费的提交。原片跨场使用时，不能把各场金额相加。{reviewed && "本版未用只统计整条未采用的原片，旧版用过的也可能在此列。"}</p>
        <div className="ss-ledger" aria-label="本场原片">
          {Object.values(data.takes).sort((a,b)=>recordedAt(a)-recordedAt(b)).map(t=>{
            const target=data.shots.find(s=>s.id===t.singleShot && [...s.used,...s.other].includes(t.id))
              ?? data.shots.find(s=>s.used.includes(t.id)) ?? data.shots.find(s=>s.other.includes(t.id));
            return target && <button key={t.submit} data-receipt={t.id} onClick={e=>{
              e.currentTarget.closest("details")?.removeAttribute("open");
              locate(target.id,t.submit);
            }}>{t.recorded.slice(5,10)}　{t.generatedSeconds} 秒 · {creditText(t.credits)}　{!reviewed ? "尚未剪辑" : t.usedIn.length || t.inFilm ? "已采用" : "本版未用"}</button>;
          })}
        </div>
      </details>;
  return <div className={inputs?"ss-work ss-unified":"ss-work"} onPlayCapture={e => {
    if (e.target instanceof HTMLMediaElement) pauseSceneMedia(e.target);
  }}>
    <nav className="ss-shortcuts" aria-label="本场快速定位">
      {board && <button onClick={()=>jumpToSection(".ss-storyboard")}>故事板</button>}
      <button onClick={() => jumpToSection(".ss-shots")}>镜头列表</button>
      {inputs && <select aria-label="定位镜头" value={focus?.id ?? ""} onChange={e=>locate(e.target.value)}>
        <option value="" disabled>跳到镜头</option>
        {data.shots.map(s=><option key={s.id} value={s.id}>{s.id.toUpperCase()} · {s.title}</option>)}
      </select>}
      {inputs ? <button onClick={() => jumpToSection(".ss-info")}>场景信息</button> : <><button onClick={() => jumpToSection(".ss-background")}>本场背景</button>
      <button onClick={() => jumpToSection(".ss-check")}>连续性检查</button></>}
    </nav>
    {board && inputs && <SceneStoryboard key={board.sha256} episode={index.episode} part={inputs.part}
      scene={inputs.scene} binding={board} version={inputs.version} shots={data.shots} locate={locate}/>}
    <section className="ss-shots" tabIndex={-1} aria-label="镜头列表">
      <div className="ss-line ss-listhead">
        <h2>镜头列表 <small>{data.shots.length} 镜{duration>0 && <> · 正片 {seconds(duration)}</>}</small></h2>
        <div className="ss-tools">
          <input type="search" aria-label="搜索镜号或内容" placeholder="镜号、动作或台词" value={search} onChange={e => query(e.target.value)}/>
          <button disabled={!visible.length} onClick={() => {
            const next = new Set(open);
            for (const s of visible) { if (all) next.delete(s.id); else next.add(s.id); }
            setOpen(next);
            if (all) setParams(q => {q.delete("shot");q.delete("take");return q;},{replace:true});
          }}>{all ? "全部收起" : "全部展开"}</button>
        </div>
      </div>
      <div className="ss-source-info">
        <VersionLegend/>
      </div>
      {!inputs && ledger}
      {selected && !focus && <p role="alert">本场没有指定镜号，已显示本场首镜。</p>}
      {targetTake && !urlTake && <p role="alert">指定原片不属于本镜，已显示本镜的默认原片。</p>}
      {!visible.length && <p role="status">未找到匹配的镜头。<button onClick={() => query("")}>显示全部</button></p>}
      <ol ref={list} className="ss-rows">
        {visible.map(s => {
          const active=open.has(s.id);
          const pick=(focus===s && urlTake) || chosen[s.id];
          const originals=originalTakes(s,data.takes,pick || undefined);
          const take=(pick && data.takes[pick]) || originals.first;
          const summary=s.id+"-label";
          const frames="clips" in s ? cutFrames(s) : s.end-s.start;
          const pending=!reviewed?"尚未剪辑":frames?undefined:"本版未剪入";
          return <li key={s.id} data-shot={s.id}>
            <section className={"ss-row"+(active?" is-open":"")} aria-labelledby={summary}>
              {inputs && <ShotState key={[...s.used,...s.other].join("/")} identity={["retake",index.episode,inputs.part,data.id,s.id,...s.used,...s.other].join("/")}
                used={!!s.used.length} available={!!(s.used.length+s.other.length)}/>}
              <ShotHeading id={s.id} title={s.title} active={active} originals={originals} take={take}
                after={frames?frames/fps:undefined} pending={pending}
                poster={"board" in s && s.board ? mediaUrl(s.board.image) : undefined}
                toggle={()=>toggle(s)} onChoose={id=>choose(s,id)}/>
              <div id={s.id+"-body"} hidden={!active}>
                {active && ("clips" in s ? data.schema===2 && <SeriesSources unified={!!inputs} shot={s} data={data} take={take}
                  originals={originals} onChoose={id=>choose(s,id)}/> :
                  take && data.schema===1 && <ShotSources shot={s} data={data} index={index} take={take} originals={originals}
                    onChoose={id => choose(s,id)} onJump={locate}/>)}
              </div>
              {inputs?.render(s.id)}
            </section>
          </li>;
        })}
      </ol>
    </section>
    <section role={inputs?"region":"complementary"} className="ss-info" tabIndex={-1} aria-label={inputs?"场景信息":"本场资料"}>
      {inputs && <><h2>场景信息</h2>{inputs.info}</>}
      {inputs && ledger}

      {data.schema===1 ? <>
        <Backdrops data={data} onJump={locate}/>
        <SceneComparison index={index} data={data} onJump={locate}/>
      </> : <SeriesInfo data={data} onJump={locate}/>}
    </section>
  </div>;
}
