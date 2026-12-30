import { PageNavigation } from "./PageNavigation";
import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { mediaUrl } from "../api";
import { reviewHref } from "../lib/reviewNavigation";
import ThemeSongs from "./ThemeSongs";
import "./GameMusic.css";

const endpoint = "/api/game-capture/music";
const names = { original: "游戏原声", A: "A · 忠实版", B: "B · 改编版" };
type Version = keyof typeof names;
type Track = { id: number; start: number; end: number; loop: boolean; peaks: number[];
  versions: Partial<Record<Version, {file: string; sha256: string}>>; selected: Version | null; stale: boolean };
type Scene = { game: string; batch: string; place: string; title: string; scene?: string; episode?: string;
  cues: {track: number; start: number; end: number; batch?: string; shot?: string}[] };
type Catalog = { revision: string; tracks: Track[]; scenes: Scene[]; current: boolean; levels: Record<string, number> };
const code = (k: number) => String(k).padStart(3, "0");
const time = (ms: number) => Math.floor(ms / 60000) + ":" + String(Math.floor(ms / 1000) % 60).padStart(2, "0") + "." + String(ms % 1000).padStart(3, "0");
const where = (s: Scene) => s.episode ? s.episode.toUpperCase() + " · " + s.scene?.toUpperCase() : "未分集";

async function request(url: string, body?: object): Promise<Catalog> {
  const result = await fetch(url, body ? { method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify(body) } : {cache: "no-store"});
  const data = await result.json();
  if (!result.ok) throw Error(data.detail?.message ?? "无法加载曲库");
  return data;
}

function CompareOpening() {
  const [playing, setPlaying] = useState("");
  const [error, setError] = useState(false);
  const active = useRef<HTMLAudioElement | null>(null);
  const timer = useRef<number>();
  function stop() {
    window.clearInterval(timer.current);
    active.current?.pause();
    active.current = null;
  }
  useEffect(() => stop, []);
  function compare(article: HTMLElement) {
    if (active.current) {
      stop();
      setPlaying("");
      return;
    }
    setError(false);
    article.querySelectorAll("audio").forEach(el => el.pause());
    function start(version: "A" | "B") {
      const player = article.querySelector<HTMLAudioElement>(`audio[data-version="${version}"]`)!;
      active.current = player;
      setPlaying(version);
      player.currentTime = 0;
      player.play().catch(() => {
        if (active.current !== player) return;
        stop();
        setPlaying("");
        setError(true);
      });
      timer.current = window.setInterval(() => {
        const finished = player.ended || player.currentTime >= 8;
        if (!finished && !player.paused) return;
        stop();
        if (finished && version === "A") start("B");
        else setPlaying("");
      }, 50);
    }
    start("A");
  }
  return <>
    <button type="button" className="gm-compare" aria-pressed={!!playing}
      onClick={e => compare(e.currentTarget.closest("article")!)}>
      {playing ? `正在听 ${playing} · 停止对比` : "对比开头 8 秒 · A → B"}
    </button>
    {error && <small role="alert">无法连续播放，请单独点播。</small>}
  </>;
}

export default function GameMusic({ drama }: { drama: string }) {
  const [query, change] = useSearchParams();
  if (drama === "ai_videos/xianjian_retake" && query.get("songs") === "1") {
    return <ThemeSongs drama={drama} back={() => {
      const next = new URLSearchParams(query);
      next.delete("songs");
      change(next);
    }} />;
  }
  return <ScoreLibrary drama={drama} />;
}

function ScoreLibrary({ drama }: { drama: string }) {
  const [query, change] = useSearchParams();
  const [data, set] = useState<Catalog>();
  const [error, warn] = useState("");
  const [saving, busy] = useState(false);
  const [search, find] = useState("");
  const [part, filter] = useState("");
  const [pending, only] = useState(false);
  const [matched, match] = useState(true);
  const [reload, refresh] = useState(0);
  useEffect(() => {
    let live = true;
    request(endpoint + "?" + new URLSearchParams({drama})).then(d => {
      if (live) { set(d); warn(""); }
    }).catch(e => { if (live) warn(e.message); });
    return () => { live = false; };
  }, [drama, reload]);
  const retry = <p role="alert">{error} <button onClick={() => refresh(v => v+1)}>重新加载</button></p>;
  if (!data) return error ? retry : <p role="status">正在核对音频与场次…</p>;
  const tracks = data.tracks.map(t => ({ ...t, uses: data.scenes.filter(s => s.cues.some(c => c.track === t.id)) }));
  const needle = search.trim().toLowerCase();
  const matches = (s: Scene) => (!part || s.episode === part) && (/^[sg]\d+$/.test(needle)
    ? s.scene === needle || s.game.toLowerCase() === needle
    : [s.game, s.title, s.place, where(s)].join(" ").toLowerCase().includes(needle));
  const visible = tracks.filter(t => (!pending || !t.selected) && (!part || t.uses.some(s => s.episode === part)) &&
    (!needle || code(t.id).includes(needle) || t.uses.some(matches)));
  const track = visible.find(t => t.id === Number(query.get("track") ?? 31)) ?? visible[0];
  const go = (id: number) => {
    const next = new URLSearchParams(query);
    next.set("track", code(id));
    change(next, {replace:true});
  };
  const save = async (version: Version | null) => {
    busy(true);
    try {
      set(await request(endpoint, {drama, version, track: track.id, revision: data.revision}));
      warn("");
    } catch (e) { warn((e as Error).message); } finally { busy(false); }
  };
  const uses = track?.uses.filter(s => (!part || s.episode === part) && (code(track.id).includes(needle) || matches(s))) ?? [];
  return <section className="gm" aria-label="实机配乐">
    <header><div><small>仙剑奇侠传　/　声音与音乐</small><h1>实机配乐 · 试听与选版</h1></div>
      <span>已选 {tracks.filter(t => t.selected).length} / {tracks.length} 曲　·　乐团版 {tracks.reduce((n,t) => n+Number(!!t.versions.A)+Number(!!t.versions.B), 0)} / {tracks.length*2}</span>
    </header>
    {drama === "ai_videos/xianjian_retake" && <button type="button" onClick={() => {
      const next = new URLSearchParams(query);
      next.set("songs","1");
      change(next);
    }}>试听主题曲与片尾曲 →</button>}
    {error && retry}
    {!data.current && <p role="alert">分镜或分集资料已变化，以下为旧版对应。重新核对前暂停剪辑取用。</p>}
    <div className="gm-columns">
      <PageNavigation><div className="gm"><input type="search" placeholder="搜索曲号、地点、G032、S32" aria-label="搜索曲目" value={search} onChange={e => find(e.target.value)} />
        <div className="gm-filter"><select aria-label="筛选分集" value={part} onChange={e => filter(e.target.value)}>
          <option value="">全部集数</option>{Array.from(new Set(data.scenes.map(s => s.episode).filter(Boolean))).map(p =>
            <option key={p} value={p}>第 {Number(p?.slice(2))} 集</option>)}
        </select><label><input type="checkbox" checked={pending} onChange={e => only(e.target.checked)} /> 仅待选</label></div>
        <div className="gm-list">{visible.map(t => <button key={t.id} aria-current={track === t} onClick={() => go(t.id)}>
          <b>{code(t.id)}</b><span>{t.uses.find(s => s.episode)?.place ?? t.uses[0]?.place ?? "实机片段"}<small>{t.uses.length} 段记录 · {((t.end-t.start)/1000).toFixed(1)} 秒</small></span>
          <small>{t.selected ? "✓ " + names[t.selected] : "待选"}</small>
        </button>)}</div>
      </div></PageNavigation>
      {track ? <article>
        <header><div><small>曲号 {code(track.id)}　/　{track.loop ? "已截取一轮" : "实录片段 · 无循环标记"}</small>
          <h2>{uses[0]?.title ?? "未归入场景的实机片段"}</h2></div>
          <strong>{track.selected ? "已选 · " + names[track.selected] : track.stale ? "文件已更新，请重选" : "尚未选版"}</strong>
        </header>
        <div className="gm-wave" aria-label="原声波形">{track.peaks.map((v,i) => <i key={i} style={{height:Math.max(3,v)+"%"}} />)}</div>
        <p>乐团采样演奏　·　A 按实机声部演奏，B 保留主旋律，调整配器和伴奏。播放中切换版本可接着听。</p>
        {!track.loop && <p>原声保留实录长度，乐团版按曲谱收尾，时长可能不同。</p>}
        <div className="gm-filter">
        {track.versions.A && track.versions.B && <CompareOpening key={track.versions.A.sha256 + track.versions.B.sha256} />}
        <label><input type="checkbox" checked={matched} onChange={e => {
          const on = e.currentTarget.checked;
          match(on);
          e.currentTarget.closest("article")?.querySelectorAll("audio").forEach(el => {
            el.volume = on ? Number(el.dataset.level) : 1;
          });
        }} /> 对齐三版试听响度</label>
        </div>
        {(Object.keys(names) as Version[]).map(k => {
          const file = track.versions[k];
          return <div className="gm-version" key={track.id+k}>
            <b>{names[k]}</b>
            {file ? <audio controls preload="metadata" aria-label={names[k]} src={mediaUrl(file.file, parseInt(file.sha256.slice(0,12),16))}
              data-level={data.levels[file.sha256] ?? 1} data-version={k}
              onLoadedMetadata={e => { if (matched) e.currentTarget.volume = Number(e.currentTarget.dataset.level); }}
              onPlay={e => { const player = e.currentTarget; player.closest("article")?.querySelectorAll("audio").forEach(a => {
                if (a !== player && !a.paused) {
                  const time = a.currentTime;
                  a.pause();
                  const score = k === "original" ? a : player;
                  const offset = track.loop ? Math.max(0, (track.end-track.start)/1000 - (score.duration-2)) : 0;
                  const seek = time + (k === "original" ? offset : 0) - (a.dataset.version==="original" ? offset : 0);
                  player.currentTime = seek < player.duration ? Math.max(0,seek) : 0;
                }
              }); }} />
            : <span>{k === "original" ? "原声缺失或校验失败" : "待制作或核对"}</span>}
            <button disabled={!file || saving} aria-pressed={track.selected === k} onClick={() => save(track.selected === k ? null : k)}>
              {track.selected === k ? "取消选用" : "选用此版"}</button>
          </div>;
        })}
        <p>选择按曲号保存，适用于全部对应场次。未选或文件变更时，剪辑不自动替换。</p>
        <h3>使用场景 · {uses.length} 段</h3>
        <p>下方是实机时码，按原顺序列出换曲与停乐。点击曲号可切换试听。</p>
        {uses.map(s => <div key={s.game+s.batch} className="gm-use">
          <header><b>{where(s)}　{s.title}</b>
            <a href={reviewHref(drama, "game", {scene:s.game, ...(Number(s.game.slice(1)) >= 20
              ? {view:"items",category:"music",item:s.batch+"/bgm"} : {})})}>{s.game} · {s.batch} ↗</a></header>
          <div>{s.cues.map((c,i) => <button key={i} aria-current={track.id === c.track} disabled={!c.track}
            onClick={() => { find(""); only(false); go(c.track); }}>
            {c.shot && c.shot.toUpperCase()+" · "+c.batch+" · "}{c.track ? code(c.track) : "停乐"}　{time(c.start)} – {time(c.end)}</button>)}</div>
          {s.episode && data.current && <a className="gm-export" download={s.episode+"_"+s.scene+"_music.json"}
            href={endpoint+"/edit?"+new URLSearchParams({ drama, episode:s.episode, scene:s.scene! })}
            aria-disabled={!s.cues.every(c => !c.track || tracks.some(t => t.id === c.track && t.selected))}
            onClick={e => {if(e.currentTarget.getAttribute("aria-disabled")==="true")e.preventDefault();}}>下载本场剪辑清单</a>}
        </div>)}
      </article> : <p>没有符合条件的曲目。</p>}
    </div>
  </section>;
}
