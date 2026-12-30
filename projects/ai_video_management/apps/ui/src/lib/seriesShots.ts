import { fetchFile } from "../api";
import { safePath, snapshotRoot, type Take } from "./sceneShots";
import type { OriginalShot } from "./shotUsage";

export interface SeriesMedia {
  path:string; sha:string; title:string; audio?:string; video?:string;
}
interface Segment {
  media:string; shot:string; sourceShot?:string; sourceScene?:string; image:string; start:number; end:number;
}
export interface BoardSegment extends Segment {
  scene:string; frames?:{t:number;image:string}[];
}
export interface CutSegment extends Segment {
  ranges:{take:string;start:number;end:number}[];
}
export interface SeriesShot extends OriginalShot {
  title:string; detail:string; subtitle:string; clips:CutSegment[];
  board?:BoardSegment; draft?:string;
  references?:{path:string;name:string;role:string}[];
}
interface Edition {
  id:string; title:string; reviewed:boolean; adopted:string[];
  checks:string[]; backgrounds:{name:string;image:string;shots:string[]}[]; shots:SeriesShot[];
}
export interface BoardReview {
  folder:string; sha256:string; inputVersion:string;
  links:Record<string,{shot:string;note:string}[]>;
}
interface Entry { id:string; title:string; part:string; revision:string; count:number; storyboardReview?:BoardReview }
export interface SeriesSheet extends Omit<Entry,"count"> {
  schema:2; episode:string; partTitle:string; name:string; variants:Edition[]; fps:number;
  takes:Record<string,Take>; media:Record<string,SeriesMedia>;
}
export type EditionSheet = Omit<SeriesSheet,"variants"> & Omit<Edition,"id"|"title"|"adopted"> & { edition:string };

const digest = (s:string) => /^[a-f0-9]{64}$/.test(s);
const unique = (items:string[]) => new Set(items).size === items.length;
const sceneId = /^s[1-9]\d*$/;
const partId = /^(?:ep\d+|extra)$/;
const notFound = "未找到该场，请从左侧「逐场核对」选择场次。";

export async function loadSeriesScene(episode:string, scene:string, part?:string):Promise<SeriesSheet> {
  if (!sceneId.test(scene) || (part && !partId.test(part)) ||
      !safePath(episode,"ai_videos") || !/\/episodes\/ep\d+$/.test(episode)) throw Error(notFound);
  const root=snapshotRoot(episode);
  const manifest:{numbering?:string;schema:number;episode:string;scenes:Entry[]} = JSON.parse((await fetchFile(root+"/series.json")).content);
  if (manifest.schema!==2 || manifest.episode!==episode || !manifest.scenes?.length ||
      !unique(manifest.scenes.map(x=>x.part+"/"+x.id))) throw Error("逐场核对目录与剧目不匹配。");
  const candidates=manifest.scenes.filter(e=>e.id===scene && (!part || e.part===part));
  const entry=candidates.length===1 ? candidates[0] : undefined;
  if (!entry || !partId.test(entry.part)) throw Error(candidates.length>1 ? "有多集使用这个场号，请从左侧选择对应集。" : notFound);
  const file=root+(manifest.numbering==="local-v1"?"/local/":"/series/")+entry.part+"_"+scene+".json";
  const data:SeriesSheet=JSON.parse((await fetchFile(file)).content);
  const drama=episode.split("/episodes/")[0];
  const visual=(p:string)=>safePath(p,drama) && /\.(png|webp|jpe?g)$/i.test(p);
  const known=(k:string)=>Object.hasOwn(data.takes,k) && data.takes[k].id===k;
  function validMedia(m:SeriesMedia) {
    return safePath(m.path,episode+"/previews") && digest(m.sha) && Boolean(m.audio)!==Boolean(m.video) &&
      (m.video ? safePath(m.video,m.path) : safePath(m.audio ?? "",drama));
  }
  function validTake(t:Take) {
    return Boolean(t.submit && t.text) && Number.isInteger(t.generatedSeconds) && t.generatedSeconds>0 &&
      (t.credits===undefined || (Number.isSafeInteger(t.credits) && t.credits>=0)) &&
      safePath(t.video,episode) && !safePath(t.video,root) && digest(t.videoSha) &&
      t.rawPoster===root+"/original_frames/"+t.videoSha+".jpg" && digest(t.rawPosterSha ?? "") &&
      safePath(t.promptPath,episode) && t.refs.every(r=>safePath(r.snapshot,root) && (!r.thumb || safePath(r.thumb,root)));
  }
  function validSegment(c:Segment) {
    return Object.hasOwn(data.media,c.media) && visual(c.image) && c.start>=0 && c.start<c.end;
  }
  function validShot(s:SeriesShot) {
    const ids=[...s.used,...s.other];
    const b=s.board;
    return /^st[1-9]\d*$/.test(s.id) && unique(ids) && ids.every(known) &&
      (!b || (validSegment(b) && (!b.frames || b.frames.every(f=>visual(f.image))))) &&
      (!s.references || s.references.every(r=>visual(r.path))) &&
      s.clips.every(c=>validSegment(c) && data.media[c.media].video && Number.isInteger(c.start) && Number.isInteger(c.end) &&
        c.ranges.length && c.ranges.every(r=>s.used.includes(r.take) && c.start<=r.start && r.start<r.end && r.end<=c.end)) &&
      s.used.every(k=>s.clips.some(c=>c.ranges.some(r=>r.take===k)));
  }
  function validEdition(v:Edition) {
    const shots=v.shots.map(s=>s.id);
    return /^[a-z0-9_]+$/.test(v.id) && shots.length>0 && unique(shots) && v.shots.every(validShot) &&
      v.checks.length>0 && v.adopted.every(known) && v.backgrounds.length>0 &&
      v.backgrounds.every(b=>visual(b.image) && b.shots.every(k=>shots.includes(k)));
  }
  if (data.schema!==2 || data.episode!==episode || data.part!==entry.part || data.id!==scene || !(data.fps>0) ||
      data.revision!==entry.revision || !digest(data.revision) || data.variants[0]?.shots?.length!==entry.count ||
      !unique(data.variants.map(v=>v.id)) || !Object.values(data.media).every(validMedia) ||
      !Object.values(data.takes).every(validTake) || !data.variants.every(validEdition))
    throw Error("本场原片、分镜或剪辑记录与目录不符，请重新读取。");
  return entry.storyboardReview ? {...data,storyboardReview:entry.storyboardReview} : data;
}

// Bind the usage marks to one cut. Source files can be shared by multiple
// editions, so never mutate the raw receipts when switching between them.
export function selectEdition(sheet:SeriesSheet, id?:string):EditionSheet|undefined {
  const {variants,...page}=sheet;
  const choice=id ? variants.find(x=>x.id===id) : variants[0];
  if (!choice) return;
  const {shots,reviewed,checks,backgrounds,adopted}=choice;
  const takes:Record<string,Take>={};
  for (const s of shots) for (const k of [...s.used,...s.other]) {
    takes[k] ??= {...sheet.takes[k],usedIn:[],inFilm:adopted.includes(k)};
    if (s.used.includes(k)) takes[k].usedIn.push(s.id);
  }
  // In the series register uncut rows are backed by a checked submission
  // target list. The earlier episode's looser "other" list is never used here.
  const rows=shots.map(s=>s.used.length || !s.other.length ? s : {...s,submittedSources:s.other});
  return {...page,edition:choice.id,shots:rows,takes,reviewed,checks,backgrounds};
}

export function cutFrames(s:SeriesShot) {
  return s.clips.reduce((n,c)=>n+c.end-c.start,0);
}
