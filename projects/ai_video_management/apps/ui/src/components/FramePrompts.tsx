import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { fetchFile, mediaUrl } from "../api";
import { episodeParts, type Continuity } from "../lib/continuity";
import { reviewHref } from "../lib/reviewNavigation";
import { useFileChanges } from "../lib/fileEvents";
import type { Board } from "./StoryboardPreviewPage";
import { ZoomableImage } from "./ZoomableImage";
import "./ProductionCards.css";

type Frame = { title: string; image: string; prompt: string; content?: string };
type Compilation = { id: string; shots: { id: string }[] };

function thumbnail(book: Continuity, scene: string, shot: Board["scenes"][number]["shots"][number]) {
  const image = shot.image;
  if (!image?.path.startsWith(book.episode + "/") || /\.\.|\\/.test(image.path)) return null;
  const thumb = book.frameThumbs?.[scene + "/" + shot.id];
  if (thumb?.mtime === image.mtime && thumb.path.startsWith(book.episode + "/previews/") &&
      !/\.\.|\\/.test(thumb.path) && thumb.path.endsWith(".webp")) return mediaUrl(thumb.path);
  return mediaUrl(image.path, image.mtime);
}

function PromptIndex({ book, drama, part, scene, version }: {
  book: Continuity; drama: string; part: ReturnType<typeof episodeParts>[number]; scene: string; version: number;
}) {
  const [data, setData] = useState<{ board: Board; compiled: Compilation[] | null }>();
  const [error, setError] = useState("");
  const page = useRef<HTMLElement>(null);
  useEffect(() => {
    let live = true;
    setError("");
    const load = async () => {
      const [board, prompts] = await Promise.all([
        fetchFile(book.episode + "/storyboard/storyboard.json"),
        fetchFile(book.episode + "/prompts.json").catch(() => null),
      ]);
      if (live) setData({ board: JSON.parse(board.content),
        compiled: prompts ? JSON.parse(prompts.content).content.scenes : null });
    };
    load().catch(e => { if (live) setError(String(e)); });
    return () => { live = false; };
  }, [book.episode, version]);
  const ready = !!data;
  useEffect(() => {
    const main = page.current?.closest("main");
    if (main) main.scrollTop = 0;
  }, [ready]);
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p role="status">正在读取本集提示词…</p>;
  const entries = part.scenes.filter(s => !scene || s.id === scene);
  const rows = entries.map(entry => ({ entry, film: data.board.scenes.find(s => s.id === entry.id),
    video: data.compiled?.find(s => s.id === entry.id) }));
  const frames = rows.reduce((n, r) => n + (r.film?.shots.filter(t => t.framePrompt).length ?? 0), 0);
  const count = rows.reduce((n, r) => n + (r.video?.shots.length ?? 0), 0);
  const episode = book.episode.split("/").at(-1)!;
  return <article className="pc-page pc-library" ref={page}>
    <header className="pc-top"><div>4_Prompt 编译与出片</div>
      <small>{rows.length} 场　·　{frames} 镜有画面提示词　·　{data.compiled ? count + " 镜已编译视频提示词" : "视频编译记录未读取"}</small>
    </header>
    <div className="pc-head"><h1>{part.title}</h1></div>
    {rows.map(({ entry, film, video }) => <section key={entry.id}>
      <h2>{entry.title.replace(/ · 分镜预览$/, "")}<small>{film?.location}</small></h2>
      <div className="pc-top">
        <p>{film?.purpose}</p>
        {video?.shots.length ? <Link className="pc-primary" to={"/drama?" + new URLSearchParams({
          drama, episode, module: "prompts", scene: entry.id,
        })}>视频编译与出片 · {video.shots.length} 镜</Link>
          : <small>{data.compiled ? "视频提示词待编译" : "未读取编译记录"}</small>}
      </div>
      <div className="pc-grid">{film?.shots.map(t => {
        const src = thumbnail(book, entry.id, t);
        return <Link key={t.id} className="pc-tile"
        to={reviewHref(drama, "frames", { scene: entry.id, shot: t.id })}>
        <div>{src ? <img loading="lazy" src={src} alt="" /> : <div className="pc-empty">首帧待出</div>}
          <span>{t.id}　·　{Number(t.duration.toFixed(2))} 秒</span></div>
        <strong>{t.camera}</strong><small>{t.framePrompt ? "查看画面提示词" : "画面提示词待补"}</small>
      </Link>;
      })}</div>
    </section>)}
  </article>;
}

export function FramePrompts({ book, drama }: { book: Continuity; drama: string }) {
  const [params] = useSearchParams();
  const scene = params.get("scene") ?? "", shot = params.get("shot") ?? "";
  const part = episodeParts(book).find(p => scene ? p.scenes.some(s => s.id === scene) : p.id === params.get("part"));
  const [frames, setFrames] = useState<Frame[]>([]);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState("");
  const [version, setVersion] = useState(0);
  const page = useRef<HTMLElement>(null);
  const path = book.episode;
  useFileChanges(path, changes => {
    if (changes.some(p => p === "*" || p.endsWith("/storyboard.json") || p.endsWith("/prompts.json") || p.endsWith("_prompt.txt"))) setVersion(n => n + 1);
  });
  useEffect(() => {
    if (!shot) return;
    let live = true;
    const main = page.current?.closest("main");
    if (main) main.scrollTop = 0;
    setFrames([]);
    setError("");
    setCopied("");
    async function load() {
      const board: Board = JSON.parse((await fetchFile(path + "/storyboard/storyboard.json")).content);
      const selected = board.scenes.find(s => s.id === scene)?.shots.find(t => t.id === shot);
      if (!selected?.image || !selected.framePrompt) throw Error("该镜暂缺首帧或提示词。");
      const rows: Frame[] = [{ title: "首帧", image: selected.image.path, prompt: selected.framePrompt },
        ...(selected.inserts ?? []).map(i => ({
          title: "插入画面 · " + i.label, image: i.path, prompt: i.path.replace(/\.[^/.]+$/, "_prompt.txt"),
        }))];
      if (rows.some(row => [row.image, row.prompt].some(f => !f.startsWith(path + "/") || /\.\.|\\/.test(f))
        || !row.prompt.endsWith(".txt"))) throw Error("画面资料路径无效。");
      await Promise.all(rows.map(async row => {
        try { row.content = (await fetchFile(row.prompt)).content; }
        catch { /* Show remaining frames even if one prompt is not yet available. */ }
      }));
      if (live) setFrames(rows);
    }
    load().catch(e => { if (live) setError(String(e)); });
    return () => { live = false; };
  }, [path, scene, shot, version]);

  if (!shot) return part ? <PromptIndex key={part.id + scene} book={book} drama={drama} part={part} scene={scene} version={version} />
    : <p role="alert">请从左栏选择分集或镜头。</p>;
  return <article className="pc-page" ref={page}>
    <header className="pc-top"><div>{part?.title ?? book.title}　/　画面提示词</div>
      <Link to={reviewHref(drama, "board", { scene, shot })}>在故事板中查看本镜</Link></header>
    <div className="pc-head"><h1>{scene.toUpperCase()}　{shot}<span>静帧与插入画面</span></h1></div>
    {error ? <p role="alert">{error}</p> : !frames.length && <p role="status">正在读取画面…</p>}
    {frames.map(row => <section className="pc-frame" key={row.prompt}>
      <ZoomableImage src={mediaUrl(row.image)} alt={row.title} />
      <div>
        <h2>{row.title}
          {row.content && <button type="button" className="pc-primary" onClick={async () => {
            try { await navigator.clipboard.writeText(row.content!); setCopied(row.prompt); }
            catch { setError("复制失败，请选中文字复制。"); }
          }}>{copied === row.prompt ? "已复制" : "复制提示词"}</button>}
        </h2>
        <p>{row.content || "本帧的提示词尚未就绪。"}</p>
      </div>
    </section>)}
  </article>;
}
