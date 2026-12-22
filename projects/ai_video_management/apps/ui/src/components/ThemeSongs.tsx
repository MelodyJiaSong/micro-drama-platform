import { useEffect, useRef, useState } from "react";
import { fetchFile, mediaUrl } from "../api";
import "./ThemeSongs.css";

type Take = { version: "A" | "B"; sha256: string; hook?: number };
type Reference = { track:string; original:string; concert:string; times:number[]; lines:string[] };
type Song = { ref?:Reference; code: string; title: string; intent: string; sources: string; story: string; lyrics: string; takes: Take[] };
const roles = { op: "主题曲", ed: "片尾曲" };
const role = (song: Song) => song.code.startsWith("op") ? "op" : "ed";

function Melody({ drama, music }: { drama:string; music:Reference }) {
  const [position, seek] = useState(-1);
  const [version, select] = useState<"original" | "concert">("original");
  const base=drama+"/_internal/music/";
  const src=base+(version==="original" ? "original/"+music.track+".wav" : "arrangements/"+music.track+"/B/music.wav");
  const until=music.times[music.times.length-1];
  const audio = useRef<HTMLAudioElement>(null);
  useEffect(() => {
    const a=audio.current!;
    let frame=0;
    function sync() {
      seek(a.currentTime);
      if (!a.paused && a.currentTime < until) frame=requestAnimationFrame(sync);
    }
    function start() {
      cancelAnimationFrame(frame);
      sync();
    }
    a.addEventListener("play", start);
    a.addEventListener("seeked", start);
    return () => {
      cancelAnimationFrame(frame);
      a.removeEventListener("play", start);
      a.removeEventListener("seeked", start);
    };
  },[src,until]);
  let index=0;
  return <div className="theme-source">
    <header><strong>对谱填词 · {music.track}</strong>
      <div>{(["original","concert"] as const).map(v => <button key={v} aria-pressed={version===v}
        onClick={()=>{ if(version!==v) {select(v);seek(-1);} }}>{v==="original"?"游戏原曲":"乐团改编 B"}</button>)}</div>
    </header>
    <audio ref={audio} key={src} controls preload="none" aria-label={music.track+" 旋律参考"}
      src={mediaUrl(src,parseInt(music[version].slice(0,12),16))}

      />
    <div className="theme-lyric">
      {music.lines.map((line,i)=><span key={i}>{Array.from(line).map(char=>{
        const n=index++;
        return <span key={n} data-active={position>=music.times[n] && position<music.times[n+1]}>{char}</span>;
      })}</span>)}
    </div>
    <small>纯乐器参考 · 前 {until.toFixed(1)} 秒按游戏音符提示唱词</small>
  </div>;
}

export default function ThemeSongs({ drama, back }: { drama: string; back: () => void }) {
  const base = drama + "/_internal/music/themes/";
  const [songs, setSongs] = useState<Song[]>([]);
  const [error, warn] = useState("");
  const [picks, choose] = useState(() => {
    try { return { op: localStorage.getItem(base+"op"), ed: localStorage.getItem(base+"ed") }; }
    catch { return { op:null, ed:null }; }
  });
  useEffect(() => {
    let live = true;
    fetchFile(base+"listening.json").then(file => {
      const data = JSON.parse(file.content) as Song[];
      if (!data.length || data.some(s => !/^(op|ed)\d+$/.test(s.code) ||
        !s.takes.every(t => /^[AB]$/.test(t.version) && /^[0-9a-f]{64}$/.test(t.sha256)))) throw Error();
      if (live) setSongs(data);
    }).catch(() => { if (live) warn("未能读取试听清单，请刷新重试。"); });
    return () => { live = false; };
  }, [base]);
  const file = (s:Song, t:Take) => base+(s.code==="op0" ? "overture/music.wav" :
    (s.code==="ed0" ? "adapted/ed2" : s.code)+"/"+t.version+".mp3");
  const chosen = songs.flatMap(s => s.takes.filter(t => picks[role(s)] === t.sha256).map(t => ({
    role:roles[role(s)], title:s.title, version:t.version, sha256:t.sha256, file:file(s,t)
  })));
  return <section className="gm themes" aria-label="主题曲与片尾曲" onPlayCapture={event => {
    event.currentTarget.querySelectorAll("audio").forEach(a => { if (a !== event.target && !a.paused) a.pause(); });
  }}>
    <header>
      <div><small>仙剑奇侠传　/　音乐审听</small><h1>主题曲与片尾曲</h1></div>
      <button onClick={back}>返回实机配乐</button>
    </header>
    <div className="theme-picks">
      <p>片头、片尾各选一版，保存在本机浏览器。再次点选可取消。选曲不会改动场景配乐。</p>
      {songs.length >= 4 &&
        <a download="仙剑奇侠传·主题曲与片尾曲.zip" href={mediaUrl(base+"songs.zip")}>下载第一轮 8 版 MP3 和歌词</a>}
      {songs.some(s=>s.code==="op0") && <>　<a download="回首是余杭与灯还亮着.zip" href={mediaUrl(base+"themes.zip")}>下载新作与片尾改编</a></>}
      {chosen.length > 0 && <div><strong>{chosen.map(x => x.role+"《"+x.title+"》"+x.version).join("　")}</strong>　
        <a download="仙剑选曲.json" href={"data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(chosen,null,2))}>导出选曲清单</a></div>}
    </div>
    {error && <p role="alert">{error}</p>}
    {!songs.length && !error && <p role="status">正在读取歌曲…</p>}
    <div className="theme-grid">{songs.map(s => <article key={s.code} data-song={s.code}>
      <small>{roles[role(s)]}　/　{ s.intent }</small>
      <h2>{s.title}</h2>
      <p>{s.story}</p>
      {s.ref && <Melody drama={drama} music={s.ref} />}
      {s.code==="op0" ? <p><b>Codex 独立编曲 · 无人声</b>　乐器录音采样演奏</p>
        : s.code==="ed0" ? <p><b>Suno Cover · 087 原曲</b>　婶婶的视角</p>
        : <p><b>第一轮 · Suno 文字小样</b>　未使用音频参考</p>}
      {s.code==="ed2" && <small>两版的“闩”字发音不清，暂作旋律试听。</small>}
      {s.takes.map(t => {
        const url=mediaUrl(file(s,t),parseInt(t.sha256.slice(0,12),16));
        const selected=picks[role(s)] === t.sha256;
        const label=s.title+" "+t.version;
        return <div className="theme-take" key={t.sha256}>
          <div><b>{t.version}</b><audio controls preload="metadata" src={url} aria-label={label}
            onError={() => warn(label+" 无法播放，请检查音频文件。")} /></div>
          <div>{t.hook !== undefined && <button onClick={e => {
            const player=e.currentTarget.closest(".theme-take")!.querySelector("audio")!;
            player.currentTime=t.hook!;
            player.play().catch(() => warn(label+" 未能播放，请点播放器重试。"));
          }}>{s.code==="op0"?"听主题再现":s.code==="ed0"?"听人声":"听副歌"}</button>}
          <a href={url} download={label+(s.code==="op0"?".wav":".mp3")}>下载 {s.code==="op0"?"WAV":"MP3"}</a>
          <button aria-pressed={selected} aria-label={"选用 "+label} onClick={() => {
            const kind=role(s);
            const next=selected ? null : t.sha256;
            choose({...picks,[kind]:next});
            try {
              if (next) localStorage.setItem(base+kind,next);
              else localStorage.removeItem(base+kind);
            } catch { warn("浏览器无法保存，请导出选曲清单。"); }
          }}>{selected ? "✓ 已选 "+t.version : "选 "+t.version}</button></div>
        </div>;
      })}
      {!s.takes.length && <p>等待音频取回，请稍后刷新。</p>}
      <details><summary>{s.code==="op0"?"查看各段取材":"查看歌词原稿与取材"}</summary><small>{s.sources}</small><p>{s.lyrics}</p></details>
    </article>)}</div>
  </section>;
}
