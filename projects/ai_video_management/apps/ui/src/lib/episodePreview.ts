import type { TreeNode } from "../types";
import type { CutVersion, EpisodeCuts, EpisodeJoin } from "./sceneCuts";

/** 单集预览页（follow-up 326）：短剧一集的整集成片、各场剪辑、逐镜正式条与台词、审片结论、人物，一个链接看完。
 *  只读分集主版、各镜正式条与审核、/api/scene-cuts 以及可选的 `{集}/preview.json`。 */
export const STORYBOARD_PREVIEW_ROUTE = "/storyboard-preview";
export const EPISODE_PREVIEW_ROUTE = "/episode-preview";

/** 集目录名 `ep01`，或带后缀的 `ep01_largest_land_animals`（非短剧系列，follow-up 328）。 */
const EPISODE_PATH_RE = /^(ai_videos\/[^/]+)\/episodes\/(ep\d+(?:_[\w-]+)?)$/;
/** 教学视频的一个知识点 `ai_videos/edu_videos/<系列>/tNN_<slug>`（follow-up 339），只走成片模式。 */
const EDU_TOPIC_RE = /^(ai_videos\/edu_videos\/[^/]+)\/(t\d+(?:_[\w-]+)?)$/;
const EDU_DATED_TOPIC_RE = /^(ai_videos\/edu_videos\/[^/]+)\/(\d{4}-\d{2}-\d{2})\/03_production\/(t\d+(?:_[\w-]+)?)$/;

export const isEduPath = (path: string): boolean => path.startsWith("ai_videos/edu_videos/");

export function episodePreviewHref(path: string): string {
  return `${EPISODE_PREVIEW_ROUTE}?${new URLSearchParams({ path })}`;
}

export function parseEpisodePath(path: string): { dramaPath: string; episode: string } | null {
  const clean = path.replace(/\/+$/, "").replace(/\/previews\/[A-Za-z0-9_-]+$/, "");
  const m = EPISODE_PATH_RE.exec(clean) ?? EDU_TOPIC_RE.exec(clean);
  if (m) return { dramaPath: m[1], episode: m[2] };
  const dated = EDU_DATED_TOPIC_RE.exec(clean);
  if (!dated) return null;
  const day = Date.parse(`${dated[2]}T00:00:00Z`);
  return Number.isFinite(day) && new Date(day).toISOString().slice(0, 10) === dated[2]
    ? { dramaPath: dated[1], episode: dated[3] } : null;
}

/** `ep01_largest_land_animals` → 1 */
export function episodeNumber(episode: string): number {
  return Number(/^ep(\d+)/.exec(episode)?.[1] ?? NaN);
}

/** `{集}/preview.json`：这一集给人看的说明，全部可选。 */
export interface PreviewNotes {
  /** The review cut and its exact, pre-upload inputs are versioned together. */
  sha256?: string;
  seedance?: SeedancePlan;
  /** Optional group-level checks bound to the complete prompt in the review cut. */
  validation?: { id: string; sha256: string; checks: { label: string; status: string; reason?: string }[] }[];
  /** 同一帧左右各存一张 16:9 画面。右侧为几何演示，仅供对照。 */
  pairedPreview?: { path: string; sha256: string; cutSha256: string };
  /** 多集共用制作目录时，候选剪辑的展示集号。 */
  part?: string;
  /** 素材试片只需一条主音轨和有时码的静帧。未声明 kind 的预览沿用原行为。 */
  kind?: "storyboard";
  motionStudy?: {
    approved?: boolean;
    label?: string;
    title: string;
    description: string;
    fps?: number;
    images?: { caption: string; path: string }[];
    archive?: string;
    clips: { label: string; video: string; duration: number; note: string; items: FilmItem[] }[];
  };
  eyebrow?: string;
  audioTracks?: { label: string; path: string }[];
  navigation?: { label: string; href: string }[];
  downloads?: { label: string; file: string }[];
  title?: string;
  tagline?: string;
  scenes?: Record<string, { title?: string; subtitle?: string; time?: string; summary?: string }>;
  /** 外语台词原文 → 中文意思 */
  glosses?: Record<string, string>;
  cast?: { name: string; role?: string; desc?: string; image?: string }[];
  /** `s1_st1` → 审片结论；verdict 缺省时按 review.md 的「状态：」推 */
  shots?: Record<string, { verdict?: Verdict; note?: string }>;
  notes?: { title: string; items: string[] }[];
  /** 成片模式（follow-up 328）：独立成片系列（如真实尺度）给成片路径，页面按 items 时间线审片 */
  video?: string;
  duration?: number;
  chapters?: FilmChapter[];
  items?: FilmItem[];
  /** 时间线上的标记（片头卡、洞察卡等叠加物） */
  marks?: { t: number; label: string }[];
  /** 封面候选等图片 */
  images?: { path: string; caption?: string }[];
  links?: { label: string; path: string }[];
  /** 音频预览（follow-up 359 / 360）：出视频前的整集听感，`tools/audio_preview.py build` 写 `audio_preview[.<lang>].json`；
   *  有 audio 时播放器放音频，上方大图换成当前段的故事板，cues 是逐句字幕（秒） */
  audio?: string;
  cues?: { t: number; end: number; who?: string; text: string }[];
  /** 双语成片（edu_videos follow-up 006）：本页语言与可切换的语言版本 */
  lang?: string;
  languages?: { lang: string; label: string; preview: string }[];
}

/** 成片模式的说明数据文件：中文（缺省）`preview.json`，其他语言 `preview.<lang>.json`。 */
export function previewFile(path: string, lang?: string | null, audio = false): string {
  const base = audio ? "audio_preview" : "preview";
  return lang && lang !== "zh" && /^[a-z]{2}$/.test(lang) ? `${path}/${base}.${lang}.json` : `${path}/${base}.json`;
}

/** 整集音频预览（follow-up 359）：`/episode-preview?path=<集或知识点>&audio=1`。 */
export function audioPreviewHref(path: string, lang?: string | null): string {
  const q = new URLSearchParams({ path, audio: "1" });
  if (lang && lang !== "zh") q.set("lang", lang);
  return `${EPISODE_PREVIEW_ROUTE}?${q}`;
}

interface SourceFrame { image: string; label: string; sourceMs: number; previewTime: number }
export interface FilmChapter {
  id: string; title: string; t: number;
  sourceBoard?: { frames: SourceFrame[]; direction: string };
}
/** 成片里的一段：t–end 秒；chapter 对应 chapters[].id；flag 是审片结论 */
export interface ReferencePack {
  key: string;
  kind: "main" | "cover" | "reuse";
  label?: string;
  images: Array<{ path: string; tag: string; name: string; role: string; mtime?: number }>;
}
export interface SeedanceInput {
  tag: string;
  name: string;
  role: string;
  kind: "image" | "video" | "audio";
  path: string;
  sha256: string;
  bytes: number;
  seconds?: number;
  width?: number;
  height?: number;
}
export interface SeedanceGroup {
  alternatives?: SeedanceGroup[];
  space?: { localReferences?: SeedanceInput[] };
  id: string;
  title: string;
  seconds: number;
  prefix: string;
  /** One-based position in the edited timeline, including repeated takes. */
  shots: { item: number; text: string; referenceTime?: number }[];
  suffix: string;
  promptPath: string;
  promptSha256: string;
  textOnly?: boolean;
  inputs: SeedanceInput[];
}
export interface SeedancePlan {
  visualUsage?: Record<string, {
    kind: "image" | "video";
    sha256: string;
    referenceUse: "preview-only" | "generation-reference";
    purpose: string;
  }>;
  cutSha256: string;
  model: string;
  format: string;
  groups: SeedanceGroup[];
}
export function generationPrompt(group: SeedanceGroup): string {
  return [group.prefix, ...group.shots.map(s => s.text), group.suffix].join("\n");
}
export interface FilmItem {
  t: number; end: number; title: string; subtitle?: string; badge?: string; chapter?: string;
  shot?: string; note?: string; detail?: string; image?: string; video?: string; flag?: Verdict;
  frames?: { t: number; image: string; original?: string }[];
  referencePacks?: ReferencePack[];
  actionFrames?: SourceFrame[];
  source?: string;
}

/** Absolute media time remains authoritative after scrubbing, switching mixes and jumping back. */
export function stillAt(item: FilmItem | undefined, now: number): string | undefined {
  const frames = item?.frames ?? [];
  for (let i = frames.length - 1; i >= 0; i -= 1) {
    if (frames[i].t <= now) return frames[i].image;
  }
  return item?.image;
}

export function filmShotLabels(items: FilmItem[], chapters: FilmChapter[]): { scene: string; shot: string; label: string; title: string }[] {
  const counts = new Map<string, number>();
  return items.map(item => {
    const index = chapters.findIndex(chapter => chapter.id === item.chapter);
    if (index < 0) return { scene: "", shot: "", label: "", title: item.title };
    const scene = chapters[index].id;
    const number = (counts.get(scene) ?? 0) + 1;
    counts.set(scene, number);
    const shot = item.shot && /^st[1-9]\d*$/.test(item.shot) ? item.shot : `st${number}`;
    return { scene, shot, label: `Scene ${index + 1} · ${shot}`,
      title: item.title.replace(/^[\w-]+\s*·\s*/, "") };
  });
}
export const FLAG_LABEL: Record<Verdict, string> = { ok: "通过", note: "有备注", redo: "要重做", pending: "未审" };

/** 成片第 t 秒落在哪一段（按 t 升序，取最后一个起点 ≤ t 的）。 */
export function filmIndexAt(t: number, items: FilmItem[]): number {
  let hit = -1;
  items.forEach((x, i) => { if (t >= x.t) hit = i; });
  return hit;
}

export type Verdict = "ok" | "note" | "redo" | "pending";
export const VERDICT_LABEL: Record<Verdict, string> = { ok: "保留", note: "保留 · 有备注", redo: "要重出", pending: "未审" };

/** review.md「状态：」一行 → 结论。 */
export function verdictFromStatus(status: string): Verdict {
  if (!status) return "pending";
  if (/重出|不通过|不保留/.test(status)) return "redo";
  if (/备注/.test(status)) return "note";
  if (/保留|通过/.test(status)) return "ok";
  return "pending";
}

export interface Line { who: string; how: string; text: string; foreign: boolean; gloss: string }

/** 主版的对白：`Riley（美式英语）：… / Felix（拉丁语，洪亮）：…`。括号里不写英语的当外语。 */
export function parseDialogue(dialogue: string, glosses: Record<string, string> = {}): Line[] {
  const out: Line[] = [];
  for (const part of dialogue.split(" / ").map(p => p.trim()).filter(Boolean)) {
    const m = /^([^（(：:]+)[（(]([^）)]*)[）)][：:]\s*(.*)$/.exec(part) ?? /^([^：:]+)[：:]\s*(.*)$/.exec(part);
    if (!m) continue;
    const [who, how, text] = m.length === 4 ? [m[1], m[2], m[3]] : [m[1], "", m[2]];
    const foreign = /拉丁语|希腊语|外语/.test(how);
    out.push({ who: who.trim(), how, text: text.trim(), foreign, gloss: glosses[text.trim()] ?? "" });
  }
  return out;
}

export interface FilmingShot { id: string; duration: number; dialogue?: string; action?: string }
export interface FilmingScene {
  id: string; location?: string; time?: string; purpose?: string; shots: FilmingShot[];
}

export interface TakeFiles { name: string; video: string | null; review: string | null }

/** renders/ 子树（depth 2）→ 各条（新的在前），只收有 mp4 的条目录。 */
export function takesFromTree(node: TreeNode | null): TakeFiles[] {
  const dirs = (node?.children ?? []).filter(c => c.type === "directory" && /^\d{8}-\d{6}_/.test(c.name));
  return dirs.map(d => {
    const files = d.children ?? [];
    return {
      name: d.name,
      video: files.find(f => f.type !== "directory" && f.name.toLowerCase().endsWith(".mp4"))?.path ?? null,
      review: files.find(f => f.type !== "directory" && f.name === "review.md")?.path ?? null,
    };
  }).filter(t => t.video).sort((a, b) => b.name.localeCompare(a.name));
}

/** 用哪一条：本场最新正片剪辑里用到的那条优先，否则最新一条。 */
export function pickTake(takes: TakeFiles[], usedTake: string | null): TakeFiles | null {
  return (usedTake && takes.find(t => t.name === usedTake)) || takes[0] || null;
}

export function latest<T extends { version: number }>(items: T[] | undefined): T | null {
  return (items ?? []).reduce<T | null>((best, x) => (!best || x.version > best.version ? x : best), null);
}

export function latestSceneCut(cuts: EpisodeCuts | null, scene: string, version?: number): CutVersion | null {
  const versions = cuts?.scenes.find(s => s.scene === scene)?.final;
  return version === undefined ? latest(versions) : versions?.find(c => c.version === version) ?? null;
}

export function latestJoin(cuts: EpisodeCuts | null): EpisodeJoin | null {
  return latest(cuts?.joined?.final);
}

export interface PlayShot { key: string; scene: string; shot: string }

export interface TimelineShot extends PlayShot { start: number; end: number }

export function joinedShots(join: EpisodeJoin | null, sceneCuts: Record<string, CutVersion | null>): TimelineShot[] {
  return (join?.segments ?? []).flatMap((seg, i, segments) => {
    const end = Math.min(seg.start + seg.duration, segments[i + 1]?.start ?? Infinity);
    return (sceneCuts[seg.scene]?.events ?? []).map(ev => ({
      key: `${seg.scene}_${ev.shot}`, scene: seg.scene, shot: ev.shot,
      start: seg.start + ev.start, end: Math.min(end, seg.start + ev.start + ev.duration),
    })).filter(ev => ev.end > ev.start);
  });
}

/** 整集成片里的某一秒是哪场哪镜：场段起点（含叠化重叠）+ 本场剪辑里的镜头起点。 */
export function shotAt(t: number, join: EpisodeJoin | null, sceneCuts: Record<string, CutVersion | null>): PlayShot | null {
  if (!join) return null;
  let hit = null as null | { scene: string; local: number };
  for (const seg of join.segments) if (t >= seg.start) hit = { scene: seg.scene, local: t - seg.start };
  if (!hit) return null;
  const cut = sceneCuts[hit.scene];
  let shot = cut?.events[0]?.shot ?? "";
  for (const ev of cut?.events ?? []) if (hit.local >= ev.start) shot = ev.shot;
  return shot ? { key: `${hit.scene}_${shot}`, scene: hit.scene, shot } : null;
}

/** 某场某镜在整集成片里从第几秒开始（跳转用）。 */
export function shotStart(key: string, join: EpisodeJoin | null, sceneCuts: Record<string, CutVersion | null>): number | null {
  const boundary = key.lastIndexOf("_");
  if (boundary < 1) return null;
  const scene = key.slice(0, boundary), shot = key.slice(boundary + 1);
  const seg = join?.segments.find(s => s.scene === scene);
  const ev = sceneCuts[scene]?.events.find(e => e.shot === shot);
  return seg && ev ? seg.start + ev.start : null;
}

export function clock(seconds: number): string {
  const s = Math.max(0, Math.round(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}
