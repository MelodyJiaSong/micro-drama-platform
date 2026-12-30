import { fetchFile, mediaUrl } from "../api";

export interface SceneMenu {
  id: string; title: string; start: number; end: number; count: number; used: number; takes: number;
}
export interface ShotIndex {
  numbering?: "local-v1";
  aliases?: Record<string,{part:string;scene:string;shots:Record<string,string>;variants?:Record<string,Record<string,string>>}>;
  schema: 1; episode: string; name: string; title: string; version: string; sha: string;
  fps: number; film: string; scenes: SceneMenu[]; count: number; takes: number;
}
export interface Input {
  kind: "image" | "audio" | "video"; tag: string; name: string; role: string;
  path: string; snapshot: string; thumb?: string; sha: string; archive?: string;
}
export interface Take {
  id: string; group: string; code: string; submit: string; model: string; recorded: string;
  text: string; promptPath: string; promptSha: string; sections?: Record<string,string>;
  refs: Input[]; video: string; videoSha: string; width: number; height: number;
  frames: number; fps: number; duration: number; generatedSeconds: number; credits?: number;
  singleShot?: string; usedIn: string[]; inFilm?: boolean;
  rawPoster?: string; rawPosterSha?: string;
}
interface Excerpt {
  scene: string; id: string; title: string; start: number; end: number; clip: string; poster: string;
}
export interface ShotBoard {
  label: string; clip: string; poster: string; start: number; end: number; sha: string; source: string;
}
export interface Backdrop { name: string; take: string; ref: number; shots: string[]; takes: string[] }
export interface CutShot extends Excerpt {
  previews: ShotBoard[];
  detail: string; subtitle: string; notes: string[]; photo: number; used: string[]; other: string[];
  spans: { take: string; at: number; end: number; frame: number; last: number; time: number; sourceEnd: number; layer?: string }[];
}
export interface CompareClip extends Omit<Excerpt, "id"> { shot: string; ids: string[]; focus: number }
export interface SceneCheck { title: string; description: string; flag: string; pair: [CompareClip, CompareClip] }
export function checkKey(c: SceneCheck): string {
  return c.pair.map(p => p.ids.join("-")).join("_");
}
export interface SceneSheet {
  schema: 1; id: string; sha: string; shots: CutShot[]; takes: Record<string, Take>; checks: SceneCheck[]; backgrounds: Backdrop[];
}
export function shotsHref(path: string, scene: string, shot?: string, take?: string, part?:string, edition?:string): string {
  const query = new URLSearchParams({ path, view: "shots", scene });
  if (part) query.set("part",part);
  if (edition) query.set("edition",edition);
  if (shot) query.set("shot", shot);
  if (take) query.set("take", take);
  return "/episode-preview?" + query;
}
export function filmHref(index: ShotIndex, scene: string, shot?: string): string {
  // First-scene pickup numbers are not in ascending order. Link the film by cut item ID.
  const query = new URLSearchParams({ path: index.film, scene, v: index.sha.slice(0,12) });
  if (shot) {
    const source=Object.entries(index.aliases?.[scene]?.shots ?? {}).find(([,id])=>id===shot)?.[0];
    query.set("shot", scene + "_" + (source ?? shot));
  }
  return "/episode-preview?" + query;
}
export function frameTime(frame: number, fps: number, exact = false): string {
  const pad = (n: number) => String(n).padStart(2,"0");
  return pad(Math.floor(frame / fps / 60)) + ":" + pad(Math.floor(frame / fps) % 60)
    + (exact ? "." + pad(Math.floor(frame % fps * 100 / fps)) : "");
}
export function assetUrl(path: string, digest: string): string {
  return mediaUrl(path, Number.parseInt(digest.slice(0, 12), 16));
}
export function snapshotRoot(path: string): string {
  return path + "/_internal/scene_shots";
}
export function cutMedia(index: ShotIndex, file: string): string {
  return assetUrl(snapshotRoot(index.episode) + "/" + index.sha.slice(0,12) + "/" + file, index.sha);
}
export function safePath(path: string, root: string) {
  return typeof path === "string" && path.startsWith(root + "/") &&
    !path.includes("\\") && path.split("/").every(segment => segment && segment !== "." && segment !== "..");
}
export async function loadShotIndex(path: string): Promise<ShotIndex> {
  if (!/^ai_videos\/[^/\\]+(?:\/[^/\\]+)*\/episodes\/ep\d+$/.test(path) || !safePath(path, "ai_videos"))
    throw Error("逐场核对链接需要指定剧目和集目录。");
  const book: ShotIndex = JSON.parse((await fetchFile(snapshotRoot(path) + "/index.json")).content);
  if (book.schema !== 1 || book.episode !== path || (!safePath(book.film,path + "/previews") || !/^[a-zA-Z0-9_-]+$/.test(book.film.slice(path.length+10))) ||
      !/^[a-f0-9]{64}$/.test(book.sha) || !(book.fps > 0) || !book.scenes?.length ||
      book.scenes.some(s => !/^s[1-9]\d*$/.test(s.id) || !s.count) ||
      new Set(book.scenes.map(s => s.id)).size !== book.scenes.length)
    throw Error("本集的核对目录与正片信息不匹配。");
  return book;
}
export async function loadSceneSheet(index: ShotIndex, scene: string): Promise<SceneSheet> {
  const entry = index.scenes.find(s => s.id === scene);
  if (!entry) throw Error("当前集还没有这个场次。");
  const root = snapshotRoot(index.episode);
  const file = index.numbering ? root + "/local/" + index.episode.split("/").at(-1) + "_" + scene + ".json" : root + "/" + index.sha.slice(0,12) + "/" + scene + ".json";
  const data: SceneSheet = JSON.parse((await fetchFile(file)).content);
  const localClip = (clip: Pick<Excerpt,"poster"|"clip">) =>
    /^[\w-]+\.mp4$/.test(clip.clip) && /^[\w-]+\.jpg$/.test(clip.poster);
  const belongs = (id: string) => data.shots.some(s => s.id === id);
  const checkIds = data.checks.map(checkKey);
  function validTimings(s: CutShot) {
    let cursor = s.start;
    for (const span of s.spans) {
      if (!s.used.includes(span.take) || !(span.time >= 0 && span.time < span.sourceEnd &&
          span.sourceEnd <= data.takes[span.take]?.duration) ||
          !(s.start <= span.at && span.at < span.end && span.end <= s.end)) return false;
      if (span.layer) continue;
      if (span.at !== cursor) return false;
      cursor = span.end;
    }
    return cursor === s.end && s.end > s.start;
  }
  if (data.schema !== 1 || data.sha !== index.sha || data.id !== scene || data.shots.length !== entry.count ||
      new Set(data.shots.map(s => s.id)).size !== data.shots.length || new Set(checkIds).size !== checkIds.length ||
      !data.checks.length || data.checks.some(c => c.pair.length !== 2 || c.pair.some(p =>
        p.scene !== scene || !localClip(p) || !p.ids.length || !p.ids.every(belongs) || p.focus < p.start || p.focus >= p.end)) ||
      !data.backgrounds?.length || data.backgrounds.some(bg => !bg.shots.every(belongs) || data.takes[bg.take]?.refs?.[bg.ref]?.kind !== "image") ||
      data.shots.some(s => !localClip(s) || s.scene !== scene || !s.used.length || !/^st[1-9]\d*$/.test(s.id)
        || !s.previews?.length || s.previews.some(b => !safePath(b.clip,root) || !safePath(b.poster,root))
        || new Set([...s.other,...s.used]).size !== s.other.length + s.used.length
        || !validTimings(s) || s.used.some(k => !s.spans.some(p => p.take === k))
        || [...s.other, ...s.used].some(k => !Object.hasOwn(data.takes,k) || data.takes[k].id !== k)) ||
      Object.values(data.takes).some(t => !t.submit || !(t.duration > 0) || (t.singleShot && !belongs(t.singleShot))
        || !Number.isInteger(t.generatedSeconds) || t.generatedSeconds <= 0
        || (t.credits !== undefined && (!Number.isSafeInteger(t.credits) || t.credits < 0))
        || !safePath(t.video,index.episode) || t.video.startsWith(root+"/") || !safePath(t.promptPath,index.episode)
        || !/^[a-f0-9]{64}$/.test(t.videoSha)
        || (t.rawPoster !== undefined && (t.rawPoster !== root+"/original_frames/"+t.videoSha+".jpg"
          || !/^[a-f0-9]{64}$/.test(t.rawPosterSha ?? "")))
        || !t.text || !t.usedIn.every(belongs) || t.refs.some(r => !safePath(r.snapshot,root) || (r.thumb && !safePath(r.thumb,root)))))
    throw Error("本场镜头、原条或参考与当前剪辑版本不符，请重新加载。");
  return data;
}


// Keep just one audible track while inspecting several open shots. Comparison players
// run side by side and start muted, so their own controls keep working as a pair.
export function pauseSceneMedia(target: HTMLElement) {
  const pair = target.closest(".ss-pair");
  target.closest(".ss-work")?.querySelectorAll<HTMLMediaElement>("video,audio").forEach(media => {
    if (media !== target && !pair?.contains(media) && !media.paused) media.pause();
  });
}
