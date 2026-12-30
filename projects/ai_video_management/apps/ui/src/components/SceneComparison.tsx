import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { checkKey, cutMedia, frameTime, pauseSceneMedia, type CompareClip, type SceneSheet, type ShotIndex } from "../lib/sceneShots";

type Marks = Record<string,"已看"|"待修">;
function previous(key: string): Marks {
  try { return JSON.parse(localStorage.getItem(key) || "{}") || {}; }
  catch { return {}; }
}

export function SceneComparison({ index, data, onJump }: {
  index: ShotIndex; data: SceneSheet; onJump: (id: string) => void;
}) {
  const key = ["shot-checks",index.episode,index.sha,data.id].join("/");
  const dialog=useRef<HTMLDialogElement>(null);
  const [params, setParams] = useSearchParams();
  const check = params.get("check");
  const checkIds = data.checks.map(checkKey);
  const selected = checkIds.findIndex(id => id === check);
  const view = selected >= 0;
  const [marks,setMarks] = useState(() => previous(key));
  const [failed,setFailed] = useState(false);
  const item = data.checks[view ? selected : 0];
  const [picks, setPicks] = useState(["",""]);
  const [error,setError] = useState("");
  const [speed, setSpeed] = useState(1);
  const players = useRef<(HTMLVideoElement|null)[]>([]);
  const custom = picks.some(Boolean);
  const pair: CompareClip[] = item.pair.map((original,i) => {
    const s = data.shots.find(row => row.id === picks[i]);
    return s ? { ...s, shot:s.id, focus:s.photo, ids:[s.id] } : original;
  });
  function mark(value: "已看"|"待修") {
    const next = {...marks};
    if (next[item.title] === value) delete next[item.title]; else next[item.title] = value;
    setMarks(next);
    try { localStorage.setItem(key,JSON.stringify(next)); setFailed(false); }
    catch { setFailed(true); }
  }
  useEffect(() => {
    if (!view || !dialog.current) return;
    const box = dialog.current;
    pauseSceneMedia(box);
    box.showModal();
    return () => box.close();
  }, [selected,view]);
  function reset() {
    players.current.forEach(v => v?.pause());
    setPicks(["",""]);
    setError("");
  }
  function select(id?: string) {
    reset();
    setParams(q => {
      if (id) q.set("check",id); else q.delete("check");
      return q;
    },{replace:true});
  }
  function play() {
    setError("");
    for (const v of players.current) {
      if (!v) continue;
      v.playbackRate = speed;
      v.muted = true;
      v.currentTime = 0;
      void v.play().catch(e => {
        if (e.name !== "AbortError") setError("画面没有同时开始，请用各自的播放键查看。");
      });
    }
  }
  function seekBoth(step = 0) {
    players.current.forEach((v,i) => {
      if (v) {
        v.pause();
        const clip = pair[i];
        const frame = step === 0 ? clip.focus - clip.start : Math.floor(v.currentTime * index.fps + 0.01) + step;
        v.currentTime = (Math.max(0, Math.min(clip.end - clip.start - 1, frame)) + 0.3) / index.fps;
      }
    });
  }
  function close() {
    select();
  }
  return <section className="ss-check" tabIndex={-1} aria-label="场内连续性">
    <div className="ss-line"><h2>连续性检查</h2>
      <small>{data.checks.filter(c => marks[c.title]).length} / {data.checks.length} 已标记</small></div>
    {check && !view && <p role="status">本版没有指定的对照，请重新选择。</p>}
    <ul className="ss-checks">{data.checks.map((c,i) =>
      <li key={c.title}>
        <div className="ss-line"><b>{c.title}</b>
          <span>{c.flag && <em className={c.flag==="已发现"?"ss-bad":"ss-note"}>{c.flag}</em>}
            {marks[c.title] && <em className={marks[c.title]==="已看"?"ss-seen":"ss-bad"}>{marks[c.title]}</em>}</span>
        </div>
        <p>{c.description}</p>
        <button className="ss-compare" onClick={() => select(checkIds[i])}>▶ 对照 {c.pair.map(p => p.ids.map(k => k.toUpperCase()).join("–")).join(" / ")}</button>
      </li>)}</ul>
    <dialog className="ss-modal" data-page-lifetime="transient" ref={dialog} onCancel={close} onClick={e => {if (e.target===dialog.current) close();}} aria-label="镜头对照">
      {view && <div className="ss-pair">
        <div className="ss-line">
          <h3>{custom ? "自由对照" : item.title}</h3>
          <div className="ss-tools">
            {custom && <button onClick={reset}>恢复原配对</button>}
            <button onClick={() => seekBoth()}>定位关键帧</button>
            <button aria-label="两边同时上一帧" onClick={() => seekBoth(-1)}>‹ 上帧</button>
            <button aria-label="两边同时下一帧" onClick={() => seekBoth(1)}>下帧 ›</button>
            <select aria-label="对照播放速度" value={speed} onChange={e => {
              const rate = Number(e.target.value);
              setSpeed(rate);
              players.current.forEach(v => { if (v) v.playbackRate = rate; });
            }}>{[.25,.5,1].map(x=><option key={x} value={x}>{x}×</option>)}</select>
            <button className="ss-primary" onClick={play}>▶ 对照播放</button>
            <button onClick={close}>关闭</button>
          </div>
        </div>
        <p>{custom ? "可分别切换左右画面，检查本场任意两镜的衔接。" : item.description}</p>
        <div className="ss-two">
          {pair.map((p,i) => <div className="ss-half" key={i+"-"+p.clip+"-"+selected}>
            <video ref={v => {players.current[i]=v;}} aria-label={p.title+" 对照画面"} controls playsInline muted
              preload="auto" onLoadedMetadata={e => { e.currentTarget.playbackRate = speed; }} poster={cutMedia(index,p.poster)} src={cutMedia(index,p.clip)}
              onError={() => setError("对照片段加载失败，可点击下方镜号查看该镜。")}/>
            <div className="ss-caption">
              <span>{p.ids.map(id => <button key={id} onClick={() => { reset(); onJump(id); }}>{id.toUpperCase()}</button>)}</span>
              <time>关键帧 {frameTime(p.focus,index.fps,true)}</time>
            </div>
            <select aria-label={i===0?"左侧对照镜头":"右侧对照镜头"} value={picks[i]} onChange={e => {
              players.current.forEach(player => player?.pause());
              setPicks(picks.map((v,j) => j===i?e.target.value:v)); setError("");
            }}>
              <option value="">原配对 · {item.pair[i].title}</option>
              {data.shots.map(s => <option key={s.id} value={s.id}>{s.id.toUpperCase()} · {s.title}</option>)}
            </select>
          </div>)}
        </div>
        {error && <p role="alert" className="ss-error">{error}</p>}
        {!custom && <div className="ss-line ss-marks">
          <small>{failed?"浏览器不允许保存，离开本页后标记会丢失。":"标记只保存在此浏览器，按剪辑版本分开。"}</small>
          <div className="ss-tools">
            <button aria-pressed={marks[item.title]==="已看"} onClick={() => mark("已看")}>已看</button>
            <button aria-pressed={marks[item.title]==="待修"} onClick={() => mark("待修")}>待修</button>
          </div>
        </div>}
      </div>}
    </dialog>
  </section>;
}
