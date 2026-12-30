import { useEffect, useImperativeHandle, useRef, useState, type Ref } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { mediaUrl } from "../api";
import type { Continuity } from "../lib/continuity";
import { shotsHref } from "../lib/sceneShots";
import { StoryboardPlayer } from "./StoryboardPlayer";
import { StoryboardFeedback } from "./StoryboardFeedback";
import { SeedanceReview } from "./SeedanceReview";
import { clock, episodeNumber, filmIndexAt, filmShotLabels, FLAG_LABEL, isEduPath, previewFile, type FilmItem, type PreviewNotes, type Verdict } from "../lib/episodePreview";

const fileHref = (path: string): string => `/file/${encodeURIComponent(path)}`;

/** 单集预览页的成片模式（follow-up 328）：独立预览系列，preview.json 给成片、章节与逐段说明。
 *  音频预览（follow-up 359）：audio_preview.json 给整集配音，播放器上方大图换成当前段的故事板、叠当前那句台词，进度条与逐段卡片同成片模式。 */
export function EpisodeFilmPreview({ path, lang, audio = false, dramaPath, episode, notes, revision, dock, videoLabel, shotBook }: {
  shotBook?: Pick<Continuity, "shotScenes" | "episode">;
  videoLabel?: "分镜预览" | "剪辑审看" | "实机取材";
  dock?: { control: Ref<{ seek: (t: number) => void; pause: () => void }>; onCue: (index: number) => void };
  path: string; lang?: string | null; audio?: boolean; dramaPath: string; episode: string; notes: PreviewNotes; revision: number;
}): JSX.Element {
  const video = useRef<HTMLMediaElement | null>(null);
  const shotVideo = useRef<HTMLVideoElement | null>(null);
  const bindMedia = (el: HTMLMediaElement | null): void => { video.current = el; };
  const [now, setNow] = useState(0);
  const [params, setParams] = useSearchParams();
  const pair = !audio && notes.video && notes.seedance && notes.pairedPreview?.path &&
    notes.pairedPreview.cutSha256 === notes.sha256 ? notes.pairedPreview : undefined;
  const [brokenPair, setBrokenPair] = useState<string>();
  const paired = pair && pair.sha256 !== brokenPair ? pair : undefined;
  const showGeometry = params.get("view") === "geometry";
  const items = notes.items ?? [];
  const chapters = notes.chapters ?? [];
  const reel = audio && notes.kind === "storyboard";
  const motion = !!(reel && notes.motionStudy?.clips.length && params.get("view") === "motion");
  const studyVideo = useRef<HTMLVideoElement>(null);
  const switchView = (view: "motion" | "references" | "storyboard"): void => {
    const query = new URLSearchParams(params);
    if (view === "storyboard") query.delete("view"); else query.set("view", view);
    setParams(query, { replace: true });
  };
  const labels = isEduPath(path) || reel || notes.seedance ? filmShotLabels(items, chapters) : [];
  if (notes.seedance) {
    for (const row of labels) {
      if (/^s\d+$/i.test(row.scene)) row.label = row.scene.toUpperCase() + " · " + row.shot;
    }
  }
  const duration = notes.duration ?? (items.length ? items[items.length - 1].end : 0);
  const current = filmIndexAt(now, items);
  const strip = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const track = strip.current;
    const button = track?.querySelector<HTMLElement>('[aria-current="step"]');
    if (!track || !button) return;
    const revealItem = (row: HTMLElement, item: HTMLElement): void => {
      if (row.scrollWidth <= row.clientWidth) return;
      const { left, right } = row.getBoundingClientRect();
      const box = item.getBoundingClientRect();
      if (box.left < left || box.right > right) row.scrollLeft += box.left - left - (row.clientWidth - box.width) / 2;
    };
    const reveal = (): void => {
      revealItem(track, button);
      const tabs = track.parentElement?.querySelector<HTMLElement>(".ep-scene-timeline");
      const selected = tabs?.querySelector<HTMLElement>('[aria-selected="true"]');
      if (tabs && selected) revealItem(tabs, selected);
    };
    reveal();
    if (typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(reveal);
    observer.observe(track);
    return () => observer.disconnect();
  }, [current, reel, motion]);
  const cur: FilmItem | undefined = items[current];
  const review = shotBook?.shotScenes?.find(s => (s.sourceScene ?? s.id) === cur?.chapter &&
    (!s.part || (notes.sha256 && s.cuts?.[notes.sha256])));
  const chapter = chapters.find(c => c.id === cur?.chapter);
  const sourceFrames = cur?.actionFrames ?? chapter?.sourceBoard?.frames;
  const chapterClass = (id?: string): string => `ep-s${Math.max(0, chapters.findIndex(c => c.id === id)) % 9 + 1}`;
  const count = (v: Verdict): number => items.filter(x => (x.flag ?? "pending") === v).length;
  const ep = episodeNumber(episode);
  const cue = (notes.cues ?? []).find(c => now >= c.t && now < c.end);
  const selectedScene = params.get("scene");
  const selectedShot = params.get("shot");
  const focus = params.get("focus");
  const designs = useRef<HTMLElement>(null);
  useEffect(() => {
    if (reel && focus === "design") designs.current?.scrollIntoView?.({ block: "start" });
  }, [reel, focus, path]);
  const langHref = (l: string): string => {
    const query = new URLSearchParams(params);
    query.set("path", path);
    if (l === "zh") query.delete("lang"); else query.set("lang", l);
    return `/episode-preview?${query}`;
  };
  // Cue either cut from a scene link without changing the player's visible labels.
  const destinations = !labels.length && selectedScene ? filmShotLabels(items, chapters) : labels;
  const targetIndex = destinations.findIndex((label, i) => label.scene === selectedScene &&
    (!selectedShot || label.shot === selectedShot || items[i]?.shot === selectedShot));
  const targetTime = targetIndex >= 0 ? items[targetIndex].t + 0.05 : null;
  const positionTarget = (): void => {
    if (!video.current || targetTime === null) return;
    video.current.currentTime = targetTime;
    setNow(targetTime);
  };
  useEffect(() => {
    if (video.current && video.current.readyState >= 1) positionTarget();
  }, [targetTime, path, lang, audio]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    const clip = shotVideo.current;
    const master = video.current;
    if (!audio || !clip || !cur?.video) return;
    const offset = Math.max(0, Math.min(now - cur.t, cur.end - cur.t));
    const target = Number.isFinite(clip.duration) && clip.duration > 0 ? Math.min(offset, clip.duration) : offset;
    if (Math.abs(clip.currentTime - target) > 0.2) clip.currentTime = target;
    if (master && !master.paused && !master.ended) void clip.play().catch(() => undefined);
    else clip.pause();
  }, [audio, now, cur]);

  const seek = (t: number): void => {
    if (!video.current) return;
    if (motion) studyVideo.current?.pause();
    video.current.currentTime = t + 0.05;
    setNow(t + 0.05);
    const label = destinations[filmIndexAt(t + 0.05, items)];
    if (label?.scene) {
      const query = new URLSearchParams(params);
      if (motion) query.delete("view");
      query.set("scene", label.scene);
      query.set("shot", label.shot);
      setParams(query, { replace: true });
    } else if (motion) switchView("storyboard");
    void video.current.play().catch(() => undefined);
    if (!dock && !document.fullscreenElement) {
      const panel = reel ? video.current.closest(".ep-player") : audio ? video.current.parentElement : video.current;
      panel?.scrollIntoView?.({ behavior: "smooth", block: "nearest" });
    }
  };

  useImperativeHandle(dock?.control, () => ({ seek, pause: () => {
    video.current?.pause();
    studyVideo.current?.pause();
  } }));
  const onCue = dock?.onCue;
  useEffect(() => { if (current >= 0) onCue?.(current); }, [current, onCue]);

  return <section className={reel ? "ep-page ep-reel" : "ep-page"}>
    {!dock && motion && <header className="ep-hero">
      <p className="ep-eyebrow">动作预演 · {notes.motionStudy?.approved ? "动作已确认" : "待审"}</p>
      <h1>{notes.motionStudy!.title}</h1>
      <p className="ep-tagline">{notes.motionStudy!.description}</p>
    </header>}
    {!dock && !motion && <header className="ep-hero">
      {reel
        ? <p className="ep-eyebrow">{notes.eyebrow ?? "有声故事板"} · {items.length} 镜 · {clock(duration)}</p>
        : audio
        ? <p className="ep-eyebrow">音频预览 · {dramaPath.split("/").at(-1)} · {episode}</p>
        : videoLabel === "实机取材"
        ? <p className="ep-eyebrow">游戏素材 · 实机连看与复战</p>
        : isEduPath(path)
        ? <p className="ep-eyebrow">教学视频 · {dramaPath.split("/").at(-1)} · {episode}</p>
        : <p className="ep-eyebrow">单集预览 · EP{Number.isNaN(ep) ? episode : ep} · <Link to={`/drama?drama=${encodeURIComponent(dramaPath)}`}>{dramaPath.split("/").at(-1)}</Link></p>}
      <h1>{notes.title ?? episode}</h1>
      {(notes.languages?.length ?? 0) > 1 && <nav className="ep-modes ep-langs" aria-label="语言版本">
        {notes.languages!.map(l => <Link key={l.lang} aria-current={(notes.lang ?? "zh") === l.lang ? "page" : undefined}
          to={langHref(l.lang)}>{l.label}</Link>)}
      </nav>}
      {notes.tagline && <p className="ep-tagline">{notes.tagline}</p>}
      <ul className="ep-stats">
        <li><b>{clock(duration)}</b>{audio ? "全长" : videoLabel ?? "成片"}</li>
        {chapters.length > 0 && <li><b>{chapters.length}</b>章</li>}
        <li><b>{items.length}</b>{audio ? "镜" : "段"}</li>
        {count("ok") > 0 && <li><b>{count("ok")}</b>{FLAG_LABEL.ok}</li>}
        {count("note") > 0 && <li><b>{count("note")}</b>{FLAG_LABEL.note}</li>}
        {count("redo") > 0 && <li className="ep-warn"><b>{count("redo")}</b>{FLAG_LABEL.redo}</li>}
        {!audio && count("pending") > 0 && <li><b>{count("pending")}</b>{FLAG_LABEL.pending}</li>}
      </ul>
      <p className="ep-links">
        {shotBook && review && <Link to={shotsHref(shotBook.episode, review.sourceScene ?? review.id,
          cur?.shot?.match(/(?:^|_)(st\d+)$/)?.[1],undefined,review.part,
          notes.sha256 ? review.cuts?.[notes.sha256] : undefined)}>本场逐镜核对</Link>}
        {(reel || videoLabel) && notes.navigation?.filter(l => /^\/(storyboard-preview|episode-preview|game-capture|drama)\?/.test(l.href)).map(l =>
          <Link key={l.href} to={l.href}>{l.label}</Link>)}
        {(notes.links ?? []).map(l => <Link key={l.path} to={fileHref(l.path)}>{l.label}</Link>)}
        {(reel || pair) && notes.downloads?.filter(l => /^[A-Za-z0-9_-]+\.zip$/.test(l.file)).map(l =>
          <a key={l.file} href={mediaUrl(path + "/" + l.file, revision)} download={l.file}>{l.label}</a>)}
        {!reel && <Link to={fileHref(previewFile(path, lang, audio))}>本页说明数据</Link>}
      </p>
    </header>}

    <SeedanceReview notes={notes} current={current} master={video} seek={seek} paired={!!paired}>
    <section className="ep-player" aria-label="播放器">
      {reel && notes.audio ? <StoryboardPlayer key={path + notes.audio} notes={notes} revision={revision}
        master={video} positionTarget={positionTarget} update={setNow} seek={seek}
        initialReferences={params.get("view") === "references"}
        motion={motion} switchView={switchView} studyVideo={studyVideo} />
      : audio && notes.audio ? <div className="ep-audio-stage">
        <div className="ep-audio-frame">
          {cur?.video
            ? <video ref={shotVideo} muted playsInline preload="auto" aria-label={cur.title}
                poster={cur.image ? mediaUrl(cur.image, revision) : undefined} src={mediaUrl(cur.video, revision)} />
            : cur?.image ? <img src={mediaUrl(cur.image, revision)} alt={cur.title} /> : <span className="ep-audio-blank">{cur?.title ?? "按播放开始"}</span>}
          {cue && <p className="ep-audio-cue">{cue.who && <b>{cue.who}</b>}{cue.text}</p>}
        </div>
        <audio ref={bindMedia} controls preload="metadata" src={mediaUrl(notes.audio, revision)} onLoadedMetadata={positionTarget}
          onTimeUpdate={e => setNow(e.currentTarget.currentTime)} onSeeked={e => setNow(e.currentTarget.currentTime)}
          onPlay={() => { if (shotVideo.current) void shotVideo.current.play().catch(() => undefined); }}
          onPause={() => shotVideo.current?.pause()} />
      </div>
      : notes.video ? <video ref={bindMedia} controls playsInline preload="metadata"
        className={paired ? "ep-paired" : undefined}
        data-layer={paired ? showGeometry ? "geometry" : "review" : undefined}
        src={paired ? mediaUrl(paired.path, parseInt(paired.sha256.slice(0, 12), 16)) : mediaUrl(notes.video, revision)}
        disablePictureInPicture={!!paired}
        onError={() => { if (paired) setBrokenPair(paired.sha256); }}
        onLoadedMetadata={e => {
          if (paired && (e.currentTarget.videoWidth * 9 !== e.currentTarget.videoHeight * 32 ||
              Math.abs(e.currentTarget.duration - duration) > .1)) setBrokenPair(paired.sha256);
          else positionTarget();
        }}
        onTimeUpdate={e => setNow(e.currentTarget.currentTime)} onSeeked={e => setNow(e.currentTarget.currentTime)} /> : <p className="ep-empty">preview.json 没有 video。</p>}
      {!motion && (dock ? <div className="dr-track" role="progressbar" aria-label="分场分镜进度"
        aria-valuemin={0} aria-valuemax={items.length} aria-valuenow={current + 1}>
        {items.map((x, i) => <span key={i} style={{ flexGrow: Math.max(.1, x.end - x.t) }}
          title={labels[i]?.label + " " + x.title}
          data-break={i > 0 && x.chapter !== items[i - 1].chapter || undefined}
          data-state={i === current ? "current" : i < current ? "past" : undefined} />)}
      </div> : <div className="ep-film-track">
        {chapters.length > 0 && <div className="ep-modes ep-scene-timeline" role="tablist" aria-label="章节">
          {chapters.map((c, i) => <button key={c.id} type="button" role="tab" aria-selected={cur?.chapter === c.id}
            title={`${clock(c.t)} ${c.title}`} onClick={() => seek(items.find(x => x.chapter === c.id)?.t ?? c.t)}>
            {reel ? c.title : isEduPath(path) && /^s\d+$/.test(c.id) ? `Scene ${i + 1}` : `${clock(c.t)} ${c.title}`}</button>)}
        </div>}
        <div ref={strip} className={`ep-timeline${labels.some(label => label.label) ? " ep-shot-timeline" : ""}`} aria-label="时间线">
          {items.map((x, i) => <button key={i} type="button" className={`ep-seg ${chapterClass(x.chapter)}${i === current ? " ep-on" : ""}`}
            style={{ flexGrow: Math.max(0.1, x.end - x.t) }} title={`${clock(x.t)} ${labels[i]?.label || x.title}`}
            aria-label={`跳到 ${labels[i]?.label || x.title}`} aria-current={i === current ? "step" : undefined}
            onClick={() => seek(x.t)}>{labels[i]?.shot}</button>)}
        </div>
        {duration > 0 && (notes.marks ?? []).map(m => <button key={m.t} type="button" className="ep-mark" style={{ left: `${(m.t / duration) * 100}%` }}
          title={`${clock(m.t)} ${m.label}`} aria-label={`跳到 ${m.label}`} onClick={() => seek(m.t)} />)}
      </div>)}
      {!motion && cur && <div className="ep-now">
        <p className="ep-now-id">{clock(cur.t)}–{clock(cur.end)} · {dock && labels[current]?.scene
          ? "第 " + (chapters.findIndex(c => c.id === cur.chapter) + 1) + " 场 · " + labels[current].shot
          : labels[current]?.label || chapters.find(c => c.id === cur.chapter)?.title || ""}</p>
        <p className="ep-now-title"><b>{labels[current]?.title ?? cur.title}</b>{!dock && cur.badge && <span className="ep-badge">{cur.badge}</span>}</p>
        {!reel && cur.subtitle && <p className="ep-mute">{cur.subtitle}</p>}
        {cur.note && <p className="ep-now-note">{cur.note}</p>}
        {!dock && reel && cur.source?.startsWith("/game-capture?") && <Link to={cur.source}>实机对照</Link>}
        {reel && <StoryboardFeedback key={path} storageId={path} master={video} now={now} setNow={setNow} notes={notes} />}
      </div>}
    </section>

    </SeedanceReview>
    {!dock && !motion && <>
    {!audio && cur && sourceFrames?.length ? <section className="ep-action" aria-label={cur.actionFrames ? "交锋原帧" : "场景取材板"}>
      <div><h2>{cur.actionFrames ? cur.title : chapter?.title + " · 取材板"}</h2><span>点选原帧暂停对照 · 时间为单场实机秒数</span></div>
      <div className="ep-action-frames">
        {sourceFrames.map(frame => <button key={frame.image} type="button" onClick={() => {
          const media = video.current;
          if (!media || !Number.isFinite(frame.previewTime)) return;
          media.pause();
          media.currentTime = cur.actionFrames
            ? Math.max(cur.t, Math.min(cur.end - .01, frame.previewTime))
            : Math.max(chapter?.t ?? 0, Math.min(duration, frame.previewTime));
        }}>
          <img src={mediaUrl(frame.image, revision)} alt={(cur.actionFrames ? cur.title : chapter?.title) + " · " + frame.label} />
          <span>{frame.label} <time>{(frame.sourceMs / 1000).toFixed(2)} 秒</time></span>
        </button>)}
      </div>
      <p>{cur.actionFrames ? cur.detail : chapter?.sourceBoard?.direction}</p>
    </section> : null}
    {notes.images?.length ? <section className="ep-cast" aria-label="图片" ref={designs}>
      <h2>{pair ? "同机位对照" : reel ? "造型与空间" : videoLabel === "实机取材" ? "影视构图参考" : "封面候选"}</h2>
      <div className="ep-film-images">{notes.images.map(im => <figure key={im.path}>
        <a href={mediaUrl(im.path, revision)} target="_blank" rel="noreferrer"><img src={mediaUrl(im.path, revision)} alt={im.caption ?? im.path} loading="lazy" /></a>
        {im.caption && <figcaption>{im.caption}</figcaption>}
      </figure>)}</div>
    </section> : null}

    {notes.notes?.length ? <section className="ep-notes" aria-label="说明">
      {notes.notes.map(g => <div key={g.title}><h2>{g.title}</h2><ul>{g.items.map(i => <li key={i}>{i}</li>)}</ul></div>)}
    </section> : null}

    <section aria-label="逐段">
      {(chapters.length ? chapters : [{ id: "", title: "逐段", t: 0 }]).map((c, sceneIndex) => {
        const own = items.map((x, i) => [x, i] as const).filter(([x]) => !chapters.length || x.chapter === c.id);
        if (!own.length) return null;
        return <article key={c.id} className={`ep-scene ${chapterClass(c.id)}`} id={c.id || undefined}>
          <header>
            <span className="ep-scene-num">{clock(c.t)}</span>
            <div><h3>{!notes.seedance && labels.some(label => label.scene === c.id) ? `Scene ${sceneIndex + 1} · ` : ""}{c.title}</h3><p className="ep-mute">{own.length} {audio || notes.seedance ? "镜" : "段"}</p></div>
          </header>
          <div className="ep-shots">{own.map(([x, i]) => <div key={i} className={`ep-shot${i === current ? " ep-on" : ""}`}>
            <button type="button" className="ep-thumb" onClick={() => seek(x.t)} aria-label={`播放 ${labels[i]?.label || x.title}`}>
              {x.image ? <img src={mediaUrl(x.image, revision)} alt="" loading="lazy" /> : <span>{x.title}</span>}
              <span className="ep-dur">{clock(x.t)} · {(x.end - x.t).toFixed(1)}s</span>
            </button>
            <p className="ep-shot-meta"><b>{labels[i]?.label ? `${labels[i].label} · ${labels[i].title}` : x.title}</b>{x.badge && <span className="ep-badge">{x.badge}</span>}
              {x.flag && <span className={`ep-chip ep-v-${x.flag}`}>{FLAG_LABEL[x.flag]}</span>}</p>
            {x.subtitle && <p className="ep-mute">{x.subtitle}</p>}
            {x.detail && <p className="ep-mute">{x.detail}</p>}
            {x.note && (!notes.seedance || x.note !== x.detail) && <p className="ep-note">{x.note}</p>}
          </div>)}</div>
        </article>;
      })}
    </section>
    </>}
  </section>;
}
