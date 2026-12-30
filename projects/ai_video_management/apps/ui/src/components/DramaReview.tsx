import { lazy, Suspense, useEffect, useMemo, useRef, useState } from "react";
import { fetchFile, mediaUrl } from "../api";
import type { Continuity } from "../lib/continuity";
import type { Capture } from "../lib/gameCapture";
import { gameReviewHref } from "../lib/reviewNavigation";
import { clock, filmShotLabels, type PreviewNotes } from "../lib/episodePreview";
import { useFileChanges } from "../lib/fileEvents";
import { EpisodeFilmPreview } from "./EpisodeFilmPreview";
import { ShotCard } from "./EpisodeStoryboard";
import type { Board } from "./StoryboardPreviewPage";
import "./EpisodePreviewPage.css";
import "./DramaReview.css";

const GameCapturePage = lazy(() => import("./gameCapture/GameCapturePage"));

interface Props {
  book: Continuity;
  drama: string;
  game: boolean;
  onCapture?: (drama: string, data: Capture) => void;
}

interface Review {
  board: Board;
  reel: PreviewNotes;
  revision: number;
}

export default function DramaReview({ book, drama, game, onCapture }: Props) {
  const [visited, setVisited] = useState(!game);
  const player = useRef<{ seek: (t: number) => void; pause: () => void }>(null);
  const root = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (game) player.current?.pause();
    else setVisited(true);
    const main = root.current?.closest("main");
    if (main) main.scrollTop = 0;
  }, [game]);
  return <div ref={root} className="dr-review">
    {visited && <div hidden={game} className="dr-board">
      <ReviewBoard book={book} drama={drama} player={player} visible={!game} />
    </div>}
    {game && <Suspense fallback={<p role="status">正在加载游戏素材…</p>}>
      <GameCapturePage embedded onCapture={onCapture} />
    </Suspense>}
  </div>;
}

function ReviewBoard({ book, drama, player, visible }: Pick<Props, "book" | "drama"> & {
  player: React.RefObject<{ seek: (t: number) => void; pause: () => void }>;
  visible: boolean;
}) {
  const [data, setData] = useState<Review | null>(null);
  const [error, setError] = useState("");
  const [revision, refresh] = useState(0);
  const [current, setCurrent] = useState(0);
  const list = useRef<HTMLDivElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const boardPath = book.episode + "/storyboard/storyboard.json";
  const reelPath = book.preview + "/audio_preview.json";
  useFileChanges(book.episode, paths => {
    if (paths.some(p => p === "*" || p.endsWith("/storyboard/storyboard.json") || p === reelPath)) refresh(v => v + 1);
  });
  useEffect(() => {
    let live = true;
    Promise.all([fetchFile(boardPath), fetchFile(reelPath)]).then(([story, preview]) => {
      if (!live) return;
      const board = JSON.parse(story.content) as Board;
      const reel = JSON.parse(preview.content) as PreviewNotes;
      if (!board.scenes?.length || !reel.items?.length || !reel.audio || reel.kind !== "storyboard") {
        throw new Error("素材清单缺少可播放的有声故事板");
      }
      // Prefer a frozen preview. Otherwise use only the exact matching scene and shot.
      const packs = new Map(board.scenes.flatMap(s => s.shots.map(shot =>
        [s.id + "/" + shot.id, shot.generationPacks] as const)));
      for (const item of reel.items) {
        item.referencePacks ??= packs.get(item.chapter + "/" + item.shot);
      }
      setData({ board, reel, revision: preview.mtime });
      setError("");
    }).catch(e => { if (live) setError(String(e)); });
    return () => { live = false; };
  }, [boardPath, reelPath, revision]);

  const scenes = useMemo(() => {
    if (!data) return [];
    const labels = filmShotLabels(data.reel.items!, data.reel.chapters ?? []);
    const indices = new Map(labels.map((l, i) => [l.scene + "/" + l.shot, i]));
    return data.board.scenes.map(scene => ({
      ...scene, shots: scene.shots.map(s => {
        const index = indices.get(scene.id + "/" + s.id);
        const cue = index == null ? undefined : data.reel.items![index];
        const shot = { ...s, sourceLinks: s.sourceLinks?.filter(link => !link.url.startsWith("/episode-preview?"))
          .map(link => ({ ...link, url: gameReviewHref(link.url) })) };
        return { index, shot, cue, title: index == null ? s.id : labels[index].title, scene: scene.id };
      }),
    }));
  }, [data]);
  // Browser lazy loading can fetch dozens of full-size frames outside the
  // scrolling rail. Share one observer and keep visited thumbnails on screen.
  useEffect(() => {
    const rail = list.current;
    if (!rail || !visible || error) return;
    const images = rail.querySelectorAll<HTMLImageElement>("img[data-frame]");
    const load = (image: HTMLImageElement) => {
      const src = image.dataset.frame;
      if (src && image.getAttribute("src") !== src) image.src = src;
    };
    if (typeof IntersectionObserver === "undefined") {
      images.forEach(load);
      return;
    }
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        load(entry.target as HTMLImageElement);
        observer.unobserve(entry.target);
      }
    }, {root: rail, rootMargin: "350px 0px"});
    images.forEach(image => observer.observe(image));
    return () => observer.disconnect();
  }, [scenes, visible, error]);
  useEffect(() => {
    if (!visible) return;
    const box = list.current;
    const active = box?.querySelector<HTMLElement>('[aria-current="step"]');
    if (!box || !active) return;
    const top = active.offsetTop;
    if (top < box.scrollTop + 34 || top + active.offsetHeight > box.scrollTop + box.clientHeight)
      box.scrollTop = Math.max(0, top - box.clientHeight / 3);
  }, [current, visible, scenes]);
  if (error) return <p role="alert">无法打开故事板。{error} <button onClick={() => refresh(v => v + 1)}>重试</button></p>;
  if (!data) return <p role="status">正在读取故事板和声音…</p>;
  const { board, reel } = data;
  const shots = scenes.flatMap(scene => scene.shots);
  const active = shots.find(it => it.index === current);
  function play(time: number) {
    player.current?.seek(time);
    const el = stage.current;
    if (el && el.getBoundingClientRect().top < (el.closest("main")?.getBoundingClientRect().top ?? 0))
      el.scrollIntoView({ block: "start" });
  }
  return <section className="dr-board-content" aria-label="故事板与预览">
    <header className="dr-title">
      <div><small>{book.title}　/　故事板与预览</small><h1>{board.title}</h1></div>
      <span>{scenes.length} 场　·　{shots.length} 镜　·　{clock(reel.duration ?? 0)}</span>
    </header>
    <div className="dr-columns">
      <div ref={stage} className="dr-left">
        {active?.shot.reviewOnly && <p className="sb-legend">
          <b>仅供审看</b>　真人故事板不上传。
          <span>模型参考</span>　切换后按本镜资料包的图片编号显示。
        </p>}
        <EpisodeFilmPreview path={book.preview} audio dramaPath={drama} episode={book.episode.split("/").at(-1)!}
          notes={reel} revision={data.revision} dock={{ control: player, onCue: setCurrent }} />
        {active && <ul className="dr-detail" aria-label="当前镜头">
          <ShotCard key={active.scene + active.shot.id} scene={active.scene} shot={active.shot}
            label={active.shot.id + "　" + active.title} lang={board.lang ?? "zh"} compact plainLinks />
        </ul>}
        {reel.tagline && <p className="dr-note">{reel.tagline}</p>}
      </div>
      <div className="dr-rail" ref={list} aria-label="逐镜故事板">
        {scenes.map((scene, n) => <section key={scene.id} className="dr-scene">
          <h2>{book.scenePreviews?.find(s => s.id === scene.id)?.part?.toUpperCase()} 第 {n + 1} 场　{scene.location}<small>{scene.shots.length} 镜</small></h2>
          {scene.shots.map(({ index, shot, cue, title }) => {
            const image = cue?.image ?? shot.image?.path;
            return <button type="button" key={shot.id} disabled={!cue}
              className="dr-shot" aria-current={index === current ? "step" : undefined}
              aria-label={"从第 " + (n + 1) + " 场 " + shot.id + " 播放 · " + title}
              onClick={() => { if (cue) play(cue.t); }}>
              <span className="dr-thumb">{shot.reviewOnly && <b className="sb-thumb-label">仅供审看</b>}{image && <img key={mediaUrl(image, data.revision)} decoding="async" alt="" data-frame={mediaUrl(image, data.revision)} />}
                <small>{cue ? clock(cue.t) : "待补"}</small></span>
              <span className="dr-blurb"><strong><em>{shot.id}</em>{title}</strong>
                <span>{shot.dialogue.map(line => line.text).join(" ") || shot.action}</span></span>
            </button>;
          })}
        </section>)}
      </div>
    </div>
  </section>;
}
