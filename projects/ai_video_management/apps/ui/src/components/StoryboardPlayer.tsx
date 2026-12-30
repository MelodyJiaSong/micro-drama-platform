import { useCallback, useEffect, useRef, useState, type KeyboardEvent, type MutableRefObject, type RefObject } from "react";
import { mediaUrl } from "../api";
import { clock, filmIndexAt, stillAt, type PreviewNotes, type ReferencePack } from "../lib/episodePreview";
import "./StoryboardPlayer.css";

type Props = {
  motion?: boolean;
  switchView?: (view: "motion" | "references" | "storyboard") => void;
  studyVideo?: RefObject<HTMLVideoElement>;
  initialReferences?: boolean;
  notes: PreviewNotes;
  revision: number;
  master: MutableRefObject<HTMLMediaElement | null>;
  positionTarget: () => void;
  update: (time: number) => void;
  seek: (time: number) => void;
};

const ICONS = {
  play: "M7 4v16l13-8Z",
  pause: "M5 4h5v16H5zM14 4h5v16h-5z",
  next: "M4 5v14l11-7ZM17 5h3v14h-3z",
  prev: "M20 5v14L9 12ZM4 5h3v14H4z",
  expand: "M3 3h7v2H5v5H3zm18 0v7h-2V5h-5V3zM3 21v-7h2v5h5v2zm18 0h-7v-2h5v-5h2z",
  shrink: "M10 10H3V8h5V3h2zm4 0V3h2v5h5v2zM10 14v7H8v-5H3v-2zm4 0h7v2h-5v5h-2z",
  sound: "M3 9h4l6-5v16l-6-5H3zm13-2a7 7 0 0 1 0 10l-1.4-1.4a5 5 0 0 0 0-7.2zM19 4a11 11 0 0 1 0 16l-1.4-1.4a9 9 0 0 0 0-13.2z",
  mute: "M3 9h4l6-5v16l-6-5H3zm13 0 2.2 2.2L20.4 9l1.2 1.2-2.2 2.2 2.2 2.2-1.2 1.2-2.2-2.2-2.2 2.2-1.2-1.2 2.2-2.2-2.2-2.2z",
};
function Glyph({ icon }: { icon: keyof typeof ICONS }): JSX.Element {
  return <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d={ICONS[icon]} /></svg>;
}

/** One media clock, with no animated or rendered clip. All cues and inserts use absolute seconds. */
export function StoryboardPlayer({ notes, revision, master, update, positionTarget, seek, initialReferences, motion, switchView, studyVideo }: Props): JSX.Element {
  const stage = useRef<HTMLDivElement>(null);
  const pending = useRef<{ time: number; play: boolean } | null>(null);
  const [track, setTrack] = useState(0);
  // A file change event may arrive while someone is watching a cut. Replacing
  // audio.src during playback empties the media element and resets it to 0.
  const [mediaRevision, setMediaRevision] = useState(revision);
  const [time, setTime] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [cc, setCC] = useState(true);
  const [large, setLarge] = useState(false);
  const [warning, setWarning] = useState("");
  const [imageError, setImageError] = useState("");
  const tracks = notes.audioTracks ?? [];
  const items = notes.items ?? [];
  const duration = notes.duration ?? items.at(-1)?.end ?? 0;
  const idx = filmIndexAt(time, items);
  const cur = items[idx];
  const [showRefs, setShowRefs] = useState(!!initialReferences);
  const study = notes.motionStudy?.clips.length && switchView && studyVideo ? notes.motionStudy : null;
  useEffect(() => {
    if (motion) {
      if (pending.current) pending.current.play = false;
      master.current?.pause();
    }
  }, [motion, master]);
  const stillView = (refs: boolean): void => {
    studyVideo?.current?.pause();
    setShowRefs(refs);
    if (study) switchView?.(refs ? "references" : "storyboard");
  };
  const dual = items.some(x => x.referencePacks !== undefined);
  const referenceView = dual && showRefs;
  const picture = stillAt(cur, time);
  const caption = notes.cues?.find(x => time >= x.t && time < x.end);
  const focused = useCallback((node: HTMLAudioElement | null) => { master.current = node; }, [master]);
  const play = (el: HTMLMediaElement): void => {
    void el.play().catch(e => { if (e?.name !== "AbortError") setWarning("未能播放音轨。请重新点播放或切换配乐。"); });
  };
  const toggle = (): void => {
    const el = master.current;
    if (!el) return;
    if (el.ended && mediaRevision !== revision) {
      pending.current = { time: 0, play: true };
      setMediaRevision(revision);
      return;
    }
    if (el.paused) play(el); else el.pause();
  };
  const setPosition = (t: number): void => {
    if (!master.current) return;
    const next = Math.max(0, Math.min(t, duration));
    master.current.currentTime = next;
    setTime(next);
    update(next);
  };
  const switchMix = (next: number): void => {
    const el = master.current;
    if (!el || next === track) return;
    pending.current = { time: el.currentTime, play: !el.paused };
    el.pause();
    setMediaRevision(revision);
    setTrack(next);
  };
  const loaded = (): void => {
    const jump = pending.current;
    pending.current = null;
    setWarning("");
    if (jump) {
      setPosition(jump.time);
      if (jump.play && master.current) play(master.current);
    } else positionTarget();
  };
  useEffect(() => {
    const player = master.current;
    if (mediaRevision === revision || !player || playing || !player.paused || player.ended || pending.current) return;
    if (player.readyState > 0) pending.current = { time: player.currentTime, play: false };
    setMediaRevision(revision);
  }, [master, mediaRevision, playing, revision]);
  const full = (): void => {
    const el = stage.current;
    if (!el) return;
    if (document.fullscreenElement === el) void document.exitFullscreen();
    else if (el.requestFullscreen) void el.requestFullscreen().catch(() => setWarning("浏览器暂时不允许全屏。"));
  };
  useEffect(() => {
    const sync = (): void => setLarge(document.fullscreenElement === stage.current);
    document.addEventListener("fullscreenchange", sync);
    return () => document.removeEventListener("fullscreenchange", sync);
  }, []);
  useEffect(() => {
    // Native timeupdate can be over 200ms late. Keep only this small subtree on the faster clock.
    if (!playing) return;
    let frame = 0;
    let last = -1;
    const sync = (): void => {
      const t = master.current?.currentTime ?? 0;
      if (Math.abs(t - last) >= .025) { last = t; setTime(t); }
      frame = requestAnimationFrame(sync);
    };
    sync();
    return () => cancelAnimationFrame(frame);
  }, [playing, master]);
  useEffect(() => {
    // Leave bandwidth for the active player. Hidden reference packs can contain dozens of originals.
    if (motion) return;
    const upcoming = items.slice(Math.max(idx, 0), idx + 3);
    const paths = new Set(upcoming.flatMap(x => referenceView
      ? x.referencePacks?.[0]?.images.map(ref => ref.path) ?? []
      : x.frames?.map(f => f.image) ?? (x.image ? [x.image] : [])));
    for (const path of paths) {
      const img = new Image();
      img.fetchPriority = "low";
      img.src = mediaUrl(path, mediaRevision);
    }
  }, [idx, items, mediaRevision, motion, referenceView]);

  const shortcut = (event: KeyboardEvent<HTMLDivElement>): void => {
    if (motion || event.altKey || event.ctrlKey || event.metaKey || /INPUT|SELECT/.test((event.target as HTMLElement).tagName)) return;
    if (event.key === "ArrowRight" && items[idx + 1]) seek(items[idx + 1].t);
    else if (event.key === "ArrowLeft" && cur) seek(items[Math.max(0, idx - 1)].t);
    else if (event.key === " " && event.target === event.currentTarget) toggle();
    else if (event.key === "f") full();
    else if (event.key === "c") setCC(!cc);
    else return;
    event.preventDefault();
  };
  const action = playing ? "暂停" : time >= duration - .04 ? "重新播放" : "播放试片";
  return <div className="sr-stage" tabIndex={0} ref={stage} onKeyDown={shortcut}
    role="group" aria-label={motion ? study?.title : "有声故事板。左右方向键切换镜头，C 字幕，F 全屏"}>
    {(dual || study) && <div className="sr-views" role="group" aria-label="切换预览画面">
      <button type="button" aria-pressed={!motion && !referenceView} onClick={() => stillView(false)}>故事板</button>
      {dual && <button type="button" aria-pressed={!motion && referenceView} onClick={() => stillView(true)}>模型参考</button>}
      {study && <button type="button" aria-pressed={!!motion} onClick={() => switchView?.("motion")}>{study.label || "开场白模"}</button>}
      <span>{motion ? (study?.approved ? "动作已确认 · 仅供动作参考" : "仅审动作和走位 · 待确认") : referenceView ? "点图暂停放大 · 再点还原" : "仅供审看 · 不上传"}</span>
    </div>}
    {motion && study && studyVideo ? <MotionStudy study={study} video={studyVideo} revision={mediaRevision} /> :
    referenceView ? <ReferenceView key={idx} packs={cur?.referencePacks ?? []} revision={mediaRevision}
      pause={() => master.current?.pause()} caption={cc ? caption?.text : undefined} /> :
    <button type="button" className="sr-picture" onClick={toggle} aria-label={action}>
      {picture && picture !== imageError
        ? <img src={mediaUrl(picture, mediaRevision)} alt={cur?.title || "试片静帧"} draggable={false}
          onError={() => setImageError(picture)} />
        : <span>{cur?.title} · 静帧暂不可用</span>}
      {cc && caption && <span className="sr-caption">{caption.text}</span>}
      {!playing && (time < .12 || time >= duration - .04) &&
        <span className="sr-start"><Glyph icon="play" />{action}</span>}
    </button>}
    <audio ref={focused} preload="auto" src={mediaUrl(tracks[track]?.path ?? notes.audio!, mediaRevision)}
      onLoadedMetadata={loaded} onTimeUpdate={e => {
        if (pending.current) return;
        setTime(e.currentTarget.currentTime);
        update(e.currentTarget.currentTime);
      }}
      onSeeked={e => { setTime(e.currentTarget.currentTime); update(e.currentTarget.currentTime); }}
      onPlay={() => { setWarning(""); setPlaying(true); }}
      onPause={e => {
        setPlaying(false);
        if (pending.current) return;
        setTime(e.currentTarget.currentTime);
        update(e.currentTarget.currentTime);
      }}
      onError={() => setWarning("音轨读取失败，可尝试另一版配乐或重新打开本页。")} />
    {!motion && <div className="sr-controls">
      {warning && <span role="alert">{warning}</span>}
      <input className="sr-time" type="range" min={0} max={duration} step={.01} value={Math.min(duration, time)}
        aria-label="试片进度" aria-valuetext={clock(time)} onChange={e => setPosition(Number(e.target.value))}
        style={{ backgroundSize: String(duration ? time / duration * 100 : 0) + "% 3px" }} />
      <div className="sr-row">
        <button type="button" onClick={toggle} aria-label={playing ? "暂停播放" : "开始播放"} title={action}>
          <Glyph icon={playing ? "pause" : "play"} /></button>
        <button type="button" onClick={() => seek(items[idx - 1].t)} disabled={!items[idx - 1]} aria-label="上一镜" title="上一镜"><Glyph icon="prev" /></button>
        <button type="button" onClick={() => seek(items[idx + 1].t)} disabled={!items[idx + 1]} aria-label="下一镜" title="下一镜"><Glyph icon="next" /></button>
        <span className="sr-clock">{clock(time)} / {clock(duration)}</span>
        <span className="sr-current">{cur?.title}</span>
        <span className="sr-spacer" />
        {tracks.length > 1 && <select aria-label="切换配乐" value={track} onChange={e => switchMix(Number(e.target.value))}>
          {tracks.map((x, i) => <option value={i} key={x.path}>{x.label}</option>)}
        </select>}
        <button type="button" onClick={() => { if (master.current) master.current.muted = !muted; setMuted(!muted); }}
          aria-label={muted ? "恢复声音" : "静音"} title={muted ? "恢复声音" : "静音"}><Glyph icon={muted ? "mute" : "sound"} /></button>
        <button type="button" aria-label="字幕" title="字幕 (C)" aria-pressed={cc} onClick={() => setCC(!cc)}>字幕</button>
        <button type="button" onClick={full} aria-label={large ? "退出全屏" : "全屏"} title="全屏 (F)">
          <Glyph icon={large ? "shrink" : "expand"} /></button>
      </div>
    </div>}
  </div>;
}

function MotionStudy({ study, video, revision }: {
  study: NonNullable<PreviewNotes["motionStudy"]>; video: RefObject<HTMLVideoElement>; revision: number;
}): JSX.Element {
  const [selection, select] = useState(0);
  const [now, setNow] = useState(0);
  const [failed, fail] = useState(false);
  const clips = study.clips;
  const clip = clips[selection] ?? clips[0];
  // Decoding may return a rounded microsecond just before the requested frame.
  const active = filmIndexAt(now + .00001, clip.items);
  const item = clip.items[active];
  const fps = study.fps && study.fps > 0 ? study.fps : 0;
  const frames = Math.round(clip.duration * fps);
  const frame = Math.max(0, Math.min(frames - 1, Math.floor(now * fps + .0001)));
  const locate = (t: number): void => {
    if (!video.current) return;
    video.current.pause();
    video.current.currentTime = t;
    setNow(t);
  };
  const step = (delta: number): void => {
    const current = Math.floor((video.current?.currentTime ?? now) * fps + .0001);
    locate(Math.max(0, Math.min(frames - 1, Math.min(frames - 1, current) + delta)) / fps);
  };
  return <section className="sr-motion" aria-label="动作预演">
    <div className="sr-views" role="group" aria-label="选择白模片段">
      {clips.map((x, i) => <button type="button" key={x.video} aria-pressed={x === clip}
        onClick={() => {
          if (x === clip) return;
          video.current?.pause();
          setNow(0); fail(false); select(i);
        }}>{x.label} · {x.duration.toFixed(2)} 秒</button>)}
      <span>{clip.note}</span>
    </div>
    <video key={clip.video} ref={video} controls playsInline preload="auto" src={mediaUrl(clip.video, revision)}
      aria-label={clip.label} onError={() => fail(true)} onTimeUpdate={e => setNow(e.currentTarget.currentTime)}
      onSeeked={e => setNow(e.currentTarget.currentTime)} />
    {failed && <p role="alert">白模片段未能加载，请切换片段或刷新页面。</p>}
    <div className="sr-motion-track" role="group" aria-label="白模动作进度">
      {clip.items.map((x, i) => <button type="button" key={x.t} title={clock(x.t) + " " + x.title}
        aria-label={"定位到 " + x.title} aria-current={i === active ? "step" : undefined}
        style={{ flexGrow: x.end - x.t }} onClick={() => locate(x.t)}>{i + 1}</button>)}
    </div>
    {item && <p><b>{now.toFixed(2)} 秒　{item.title}</b>　{item.detail}</p>}
    {frames > 0 && <div className="sr-motion-tools" role="group" aria-label="逐帧查看">
      <button type="button" disabled={frame === 0} onClick={() => step(-1)}>上一帧</button>
      <span>{frame + 1} / {frames}</span>
      <button type="button" disabled={frame === frames - 1} onClick={() => step(1)}>下一帧</button>
      {study.archive && /^ai_videos\/[\w/-]+\.zip$/.test(study.archive) && <a
        href={mediaUrl(study.archive, revision)} download={study.archive.split("/").at(-1)}>下载白模与工程</a>}
    </div>}
    {!!study.images?.length && <details className="sr-motion-images">
      <summary>查看道具细节与实机对照</summary>
      <div>{study.images.map(x => <figure key={x.path}>
        <img src={mediaUrl(x.path, revision)} loading="lazy" alt={x.caption} />
        <figcaption>{x.caption}</figcaption>
      </figure>)}</div>
    </details>}
  </section>;
}

function ReferenceView({ packs, revision, caption, pause }: {
  packs: ReferencePack[]; revision: number; caption?: string; pause: () => void;
}): JSX.Element {
  const [selection, select] = useState(0);
  const [zoomed, zoom] = useState("");
  const [failed, fail] = useState<string[]>([]);
  const current = packs[selection] ?? packs[0];
  const refs = current?.images ?? [];
  const enlarged = refs.find(image => image.path === zoomed);
  const visible = enlarged ? [enlarged] : refs;
  const labels = { main: "主镜", cover: "补镜", reuse: "复用镜头" };
  return <div className="sr-picture sr-reference" role="group" aria-label="本镜模型参考">
    {packs.length > 0 && <div className="sr-pack-row">{packs.map((pack, i) =>
      <button type="button" key={pack.key} aria-pressed={pack === current} onClick={() => { select(i); zoom(""); }}>
        {pack.label || labels[pack.kind]} · {pack.key.split("_").at(-1)} · {pack.images.length} 张
      </button>)}</div>}
    {!visible.length ? <span>本镜暂无参考图</span> :
      <div className="sr-reference-grid" style={{
        gridTemplateColumns: "repeat(" + Math.ceil(Math.sqrt(visible.length)) + ",minmax(0,1fr))",
      }}>{visible.map(image =>
        <button type="button" key={image.tag} title={image.role} aria-pressed={!!enlarged}
          onClick={() => { if (!enlarged) pause(); zoom(enlarged ? "" : image.path); }}>
          {failed.includes(image.path) ? <span>参考图读取失败</span> :
            <img src={mediaUrl(image.path, revision)} alt={image.role} draggable={false}
              onError={() => fail(files => [...files, image.path])} />}
          <span><b>{image.tag}</b> {image.name}</span>
        </button>)}</div>}
    {caption && <span className="sr-caption">{caption}</span>}
  </div>;
}
