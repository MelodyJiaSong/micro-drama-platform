import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { matchesNavigation } from "./globalWorkflow";
import { gameTree, isCaptureSelection, reviewHref, type CaptureIndex } from "./reviewNavigation";
import { fetchCapture, type Capture } from "./gameCapture";
import { useFileChanges } from "./fileEvents";
import { fetchFile } from "../api";
import { shotsHref } from "./sceneShots";
import { ApiError, type TreeNode } from "../types";
import assetSchema from "../../../../../../tools/schemas/drama-assets.schema.json";

export const assetVersion = assetSchema.properties.schemaVersion.const;
const environmentFields = assetSchema.$defs.Environment.properties;
const deckId = new RegExp(environmentFields.deck.pattern);
const cardId = new RegExp(environmentFields.card.pattern);
function validSegment(id: unknown, pattern: RegExp): id is string {
  return typeof id === "string" && id !== "." && id !== ".." && pattern.test(id);
}

interface Visual { label: string; path: string; target?: string }
interface Audition extends Visual { seconds: number; text: string }
export interface CastSample extends Visual { code: string; paired: string; duration: number }
export interface VoiceTest { chosen?: string; line: string; reply: string; baseline: CastSample; takes: CastSample[] }
export interface AssetCard {
  studies?: { title: string; note: string; groups: { label: string; pictures: Visual[] }[] };
  origins?: string[]; voiceTest?: VoiceTest;
  casting?: { scene: string; character: string; label: string };
  id: string; name: string; role: string; summary: string; evidence: string;
  audition?: Audition;
  previousAudition?: Audition;
  screenTestAudio?: string;
  voiceOptions?: { text: string; takes: Visual[]; playlist: string };
  trials?: { text: string; takes: (Visual & { code: string; audio: string; seconds: number; archived?: boolean })[] };
  lines?: { scene: string; shot: string; text: string; audio?: string }[];
  images: Visual[]; sources: (Visual & { replay?: { video: string; time: number } })[]; plans?: Visual[];
  audio?: (Visual & { text: string; paired?: string })[];
  duet?: { title: string; image: string; lines: string[] };
  pins?: { x: number; y: number; target: string; title: string }[];
  shots: { scene: string; shot: string; title: string; image: string }[];
  related: string[];
}
interface SceneVideo {
  audio?: boolean; id: string; title: string; path: string; part?: string; collection?: string;
  pairedAudio?: string; shotReview?: boolean;
}
export interface FidelityEntry { id: string; title: string; path: string; digest: string }
export type EnvironmentFile = {path:string;sha256:string;version:string;ready:boolean};
export type EnvironmentCard = {id:string;deck:string;title:string;cover:EnvironmentFile;count:number;accepted:boolean;invalid:boolean;fieldReviewed?:boolean|null};
export type Area = {id:string;title:string;cards:EnvironmentCard[]};
export type InnFloor={level:1|2;path:string;sha256:string;camera:"hall"|"loft";
  pins:{card:string;title:string;x:number;y:number;extension:boolean}[]};
export type Instance = {id:string;title:string;project:EnvironmentFile;layout:EnvironmentFile;areas:Area[];
  floorMaps?:InnFloor[];
  commands?:{card:string;pose:"closed"|"open"|"window"|"ajar"|"aisle"|"desk"|"ground"|"steps"|"walk"|"story"|"story-open"|"cut"|"cut-open"|`view-${string}`;label:string;command:string}[]};
export type Site = {id:string;title:string;instances:Instance[]};
export const dramaKey = (path: string) => path.replace(/^ai_videos\//, "");
export const registryHref = (drama: string, category?: string, subject?: string, pack?: string) =>
  "/asset-library?" + new URLSearchParams({ drama: dramaKey(drama), ...(category ? {category} : {}),
    ...(subject ? {subject} : {}), ...(pack ? {pack} : {}) });
export const placeHref = (drama: string) => reviewHref(drama, "library", { kind: "background" });
export function angleHref(drama:string,instance:string,c:Pick<EnvironmentCard,"id"|"deck">){
  return reviewHref(drama,c.deck,{id:c.id,instance});
}
export type SpatialNode = {
  title:string;kind:string;parent:string|null;site:string|null;area:string|null;
  placement:{origin:number[];size:number[];yaw:number}|null;
  collections:Record<string,string>;
  states:Record<string,{inherits:string|null;lod:Record<string,{id:string}|null>;evidence:unknown}>;
  design?:string;observed?:string;reference?:string;built?:string;
};
export type SpatialTree={nodes:Record<string,SpatialNode>;passages:{start:string;end:string;kind:string;evidence:unknown}[]};
export const spaceHref=(drama:string,key:string,instance?:string,camera?:string)=>
  reviewHref(drama,"library",{kind:"background",space:key,...(instance?{instance}:{}),...(camera?{camera}:{})});
export function spacePath(tree:SpatialTree,key:string){
  const path:string[]=[];
  for(let k:string|null=key;k && tree.nodes[k] && !path.includes(k);k=tree.nodes[k].parent)path.unshift(k);
  return path;
}
export function spaceChildren(tree:SpatialTree,key:string|null){
  return Object.keys(tree.nodes).filter(id=>tree.nodes[id].parent===key);
}
type RegisteredSubject = {
  id: string; title: string;
  packages: {id: string; stage: string; costume: string; version: string}[];
};
type NavCard = Pick<EnvironmentCard, "id" | "title" | "deck"> & {count?: number};
type NavInstance = Pick<Instance, "id" | "title"> & {
  areas: (Pick<Area, "id" | "title"> & {cards: NavCard[]})[];
};
type NavSite = Pick<Site, "id" | "title"> & {instances: NavInstance[]};
export type AssetCatalog = {
  schemaVersion: typeof assetVersion; drama: string;
  categories: Record<string, RegisteredSubject[]>;
  tree: SpatialTree | null;
} & ({navigationOnly: true; sites: NavSite[]} | {navigationOnly?: false; sites: Site[]});

const islandDrama = "ai_videos/xianjian_retake";
export const islandGallery = "/xianjian-island-98/index.html";
const islandPages: TreeNode[] = [
  { type: "file", lifetime: "persistent", name: "勘景对照",
    path: "projects/ai_video_management/apps/ui/public" + islandGallery, navigation_href: islandGallery },
  { type: "file", lifetime: "persistent", name: "资产验收与交接",
    path: islandDrama + "/2_世界观人设/仙灵岛及水月宫_资产验收与交接.md" },
  { type: "file", lifetime: "persistent", name: "分项进度",
    path: islandDrama + "/2_世界观人设/_internal/island_pal98/进度.md" },
];

const hillTempleReport: TreeNode = {
  type: "file", lifetime: "persistent", name: "十里坡及山神庙 · 验收与交接",
  path: "ai_videos/xianjian_retake/2_世界观人设/background/十里坡及山神庙_分项验收.md",
};

// Standalone surveys and file URLs have no drama parameter to open their lazy branch.
export function assetPageDrama(pathname: string): string {
  if (pathname === islandGallery) return islandDrama;
  if (!pathname.startsWith("/file/")) return "";
  try {
    const file = decodeURIComponent(pathname.slice(6));
    if (file === hillTempleReport.path) return "ai_videos/xianjian_retake";
    return islandPages.some(page => !page.navigation_href && page.path === file) ? islandDrama : "";
  } catch { return ""; }
}

export function spaceTree(drama: string, base: string, tree: SpatialTree, sites: NavSite[]): TreeNode {
  const byId = new Map(sites.map(s => [s.id, s]));
  function contents(id: string, path: string, state?: NavInstance): TreeNode[] {
    const space = tree.nodes[id];
    const children = spaceChildren(tree, id).map(child => visit(child, path, state));
    // An inherited room can link back to the source on its own page. Never duplicate
    // the source camera under another instance, or highlight two leaves for one URL.
    const cards = state?.areas.find(a => a.id === space.area)?.cards ?? [];
    return [...children, ...cards.map((card): TreeNode => ({
      type: "file", path: path + "/camera/" + card.id, name: card.count == null ? card.title : card.title + " · " + card.count + "/5",
      navigation_href: angleHref(drama, state!.id, card),
    }))];
  }
  function visit(id: string, parent: string, state?: NavInstance): TreeNode {
    const space = tree.nodes[id], path = parent + "/" + id;
    const site = byId.get(id);
    const children = site ? site.instances.map((instance): TreeNode => {
      const key = path + "/instance/" + instance.id;
      return { type: "directory", path: key, name: instance.title + " · 实例",
        navigation_href: spaceHref(drama, id, instance.id), children: contents(id, key, instance) };
    }) : contents(id, path, state);
    if (drama === islandDrama && id === "isles" && !state) children.unshift(...islandPages);
    if (site && drama === "ai_videos/xianjian_retake" && id === "yuhang") {
      children.push({ type: "file", lifetime: "persistent", name: "分项验收与交接",
        path: drama + "/2_世界观人设/余杭客栈_分项验收.md" });
    }
    if (drama === "ai_videos/xianjian_retake" && id === "slope" && !state
        && byId.has("hill") && byId.has("temple")) children.push(hillTempleReport);
    return { type: "directory", path, name: space.title, children,
      navigation_href: spaceHref(drama, id, site ? undefined : state?.id) };
  }
  return { type: "directory", name: "场景背景 · " + Object.keys(tree.nodes).length + " 空间", path: base,
    navigation_href: placeHref(drama), children: spaceChildren(tree, null).map(id => visit(id, base)) };
}

export interface Continuity {
  inputScenes?: string[];
  shotScenes?: { sourceScene?:string; id: string; title: string; part?:string; cuts?:Record<string,string> }[];
  fidelity?: FidelityEntry[];
  title: string; episode: string; preview: string;
  frameThumbs?: Record<string, { path: string; mtime: number }>;
  sourceReels?: SceneVideo[];
  scenePreviews?: SceneVideo[];
  sceneCuts?: SceneVideo[];
  groups: { name: string; kind?: AssetKind; id: string; cards: AssetCard[] }[];
}
type Libraries = Record<string, Continuity>;
// An explicit review card is independent of the registry projection.
export function hasPublishedCard(book: Continuity | undefined, params: URLSearchParams): boolean {
  const deck = params.get("deck");
  const id = params.get("id");
  return !!deck && !!id && !!book?.groups.some(group =>
    group.id === deck && group.cards.some(card => card.id === id));
}
export function cardHref(drama: string, deck: string, id: string) {
  return "/drama?" + new URLSearchParams({ drama, deck, id });
}

interface ReviewNavigation {
  shotScenes?: Continuity["shotScenes"];
  fidelity?: FidelityEntry[];
  episode: string;
  frameThumbs?: Continuity["frameThumbs"];
  sourceReels?: SceneVideo[];
  scenePreviews: SceneVideo[];
  sceneCuts: SceneVideo[];
  casting?: Record<string, NonNullable<AssetCard["casting"]>>;
}

export function readBook(text: string, drama: string, navigation?: string, reportCard?: (message: string) => void): Continuity {
  const book: Continuity = JSON.parse(text);
  const local = (p: string) => p.startsWith(drama + "/") && !p.includes("..") && !p.includes("\\");
  const ids = new Set<string>();
  if (!local(book.episode) || !local(book.preview) || !book.groups.length) throw Error();
  // The production checklist binds the continuity snapshot. UI links can change independently.
  if (navigation) {
    const links: ReviewNavigation = JSON.parse(navigation);
    if (links.episode !== book.episode || !Array.isArray(links.scenePreviews) || !Array.isArray(links.sceneCuts)) {
      throw Error("审看导航与当前集不符");
    }
    book.fidelity = links.fidelity?.filter(r => /^[a-z0-9-]+$/.test(r.id) && local(r.path)
      && r.path.endsWith("/report.json") && /^[0-9a-f]{64}$/.test(r.digest));
    book.scenePreviews = links.scenePreviews;
    book.sceneCuts = links.sceneCuts;
    if (links.shotScenes && (!Array.isArray(links.shotScenes) ||
        links.shotScenes.some(s => !/^s[1-9]\d*$/.test(s.id) || !s.title?.trim() ||
          (s.cuts && Object.entries(s.cuts).some(([sha,v])=>!/^[a-f0-9]{64}$/.test(sha) || !/^[a-z0-9_]+$/.test(v))) ||
          (s.part !== undefined && !/^(ep0*[1-9]\d*|extra)$/.test(s.part))) ||
        new Set(links.shotScenes.map(s => (s.part ?? links.episode.split("/").pop())+"/"+s.id)).size !== links.shotScenes.length)) {
      throw Error("逐场核对的场号无效或重复");
    }
    book.shotScenes = links.shotScenes;
    book.sourceReels = links.sourceReels ?? book.sourceReels;
    book.frameThumbs = links.frameThumbs;
    const cards = book.groups.flatMap(g => g.cards);
    for (const [id, casting] of Object.entries(links.casting ?? {})) {
      const card = cards.find(c => c?.id === id);
      if (!card) throw Error("试镜入口未关联人物");
      card.casting = casting;
    }
  } else if (book.scenePreviews && !book.sceneCuts) {
    // Older scene lists mixed numbered cuts into the storyboard preview list.
    const isCut = (s: SceneVideo) => /\/s[1-9]\d*_cut_v[1-9]\d*$/.test(s.path);
    book.sceneCuts = book.scenePreviews.filter(isCut);
    book.scenePreviews = book.scenePreviews.filter(s => !isCut(s));
  }
  const scenePaths = new Set<string>();
  const prefix = book.episode + "/previews/";
  // One scene can have both a storyboard preview and a cut, with distinct media.
  for (const group of [book.scenePreviews, book.sceneCuts, book.sourceReels]) {
    const source = group === book.sourceReels;
    const sceneIds = new Set<string>();
    for (const scene of group ?? []) {
      const validId = source ? /^g[1-9]\d*$/.test(scene.id) && scene.part === undefined
          : group === book.sceneCuts ? /^s[1-9]\d*(?:-s[1-9]\d*)?(?:-v[1-9]\d*)?$/.test(scene.id)
        : /^s[1-9]\d*(?:-s[1-9]\d*)?$/.test(scene.id);
      if (!validId || !scene.title.trim() || sceneIds.has(scene.id) ||
          (scene.pairedAudio !== undefined && (group !== book.sceneCuts || scene.audio || !scene.pairedAudio.trim())) ||
          (scene.collection !== undefined && (!source || typeof scene.collection !== "string" || !scene.collection.trim())) ||
          !scene.path.startsWith(prefix) || !/^[a-zA-Z0-9_-]+$/.test(scene.path.slice(prefix.length)) ||
          (scene.part !== undefined && !/^ep0*[1-9]\d*$/.test(scene.part)) ||
          scenePaths.has(scene.path)) throw Error("场次视频路径或编号无效");
      sceneIds.add(scene.id);
      scenePaths.add(scene.path);
    }
  }
  const duplicateIds = new Set<string>();
  for (const group of book.groups) for (const card of group.cards) {
    if (ids.has(card?.id)) duplicateIds.add(card.id);
    if (card) ids.add(card.id);
  }
  const folders = new Set<string>();
  for (const group of book.groups) {
    if (group.kind && !Object.prototype.hasOwnProperty.call(categoryTitles, group.kind)) throw Error();
    if (!group.cards.length || !validSegment(group.id, deckId)) throw Error("资产组编号无效或组内没有卡片");
    const validateCard = (card: AssetCard) => {
      if (!validSegment(card?.id, cardId) || duplicateIds.has(card.id)) throw Error("资产卡编号无效或重复");
      const studies = card.studies;
      if (studies && (!studies.title.trim() || !studies.note.trim() || !studies.groups.length ||
          new Set(studies.groups.map(g => g.label)).size !== studies.groups.length ||
          !studies.groups.every(g => g.label.trim() && g.pictures.length &&
            g.pictures.every(v => v.label.trim() && local(v.path) && /\.(png|jpe?g|webp)$/i.test(v.path))))) {
        throw Error("人物对照图缺少分组或引用了无效图片");
      }
      if (!card.images.length ||
        (card.casting && (!/^G\d+$/.test(card.casting.scene) || !card.casting.label.trim() ||
          !card.origins?.includes(drama + "/2_世界观人设/characters/" + card.casting.character))) ||
        (card.screenTestAudio && !local(card.screenTestAudio)) ||
        (card.voiceOptions && (!card.voiceOptions.text.trim() || !card.voiceOptions.takes.length ||
          !card.voiceOptions.takes.every(t => t.label.trim()) ||
          ![card.voiceOptions.playlist, ...card.voiceOptions.takes.map(t => t.path)].every(path =>
            local(path) && path.endsWith(".mp3") && card.origins?.some(dir => path.startsWith(dir + "/"))))) ||
        [card.audition, card.previousAudition].some(t => t && (!local(t.path) || !t.path.endsWith(".mp4") ||
          !(t.seconds > 0) || !t.text)) ||
        (card.lines && !card.lines.every(l => /^s\d+$/.test(l.scene) && /^st\d+$/.test(l.shot) && typeof l.text === "string" && (l.audio === undefined || local(l.audio)))) ||
        (card.duet && (!local(card.duet.image) || !card.audio?.every(track => track.paired && local(track.paired)))) ||
        ![...card.images, ...card.sources, ...card.audio ?? [], ...card.plans ?? []].every(i => local(i.path)) ||
        card.sources.some(({ replay }) => replay && (!Number.isFinite(replay.time) || replay.time < 0 ||
          !replay.video.startsWith(prefix) || !/^[a-zA-Z0-9_-]+\/game\.mp4$/.test(replay.video.slice(prefix.length)) ||
          (book.sourceReels && !book.sourceReels.some(reel => replay.video === reel.path + "/game.mp4")))) ||
        !card.shots.every(s => local(s.image) && /^s\d+$/.test(s.scene) && /^st\d+$/.test(s.shot))) throw Error();
      if (card.trials) {
        const { text, takes } = card.trials;
        if (!text || !takes.some(t => !t.archived) || new Set(takes.map(t => t.code)).size !== takes.length ||
          takes.some(t => t.archived !== undefined && typeof t.archived !== "boolean") ||
          takes.some(t => !t.code || !t.label || !(t.seconds > 0) || !local(t.path) ||
            !t.path.endsWith(".mp4") || !local(t.audio))) throw Error();
      }
      if (card.voiceTest) {
        const { line, reply, baseline, takes, chosen } = card.voiceTest;
        const versions = [baseline, ...takes];
        if (chosen !== undefined && !takes.some(v => v.code === chosen)) throw Error();
        if (!line || !reply || !takes.length || new Set(versions.map(v => v.code)).size !== versions.length ||
          versions.some(v => !v.code || !v.label || !(v.duration > 0) || !local(v.path) || !local(v.paired))) throw Error();
      }
      const origins = card.origins ?? [];
      if (new Set(origins).size !== origins.length || origins.some(folder =>
        folders.has(folder) || !local(folder) || !folder.startsWith(drama + "/2_世界观人设/" + group.kind + "/"))) {
        throw Error("资产目录无效或重复");
      }
      origins.forEach(folder => folders.add(folder));
    };
    group.cards = group.cards.filter((card, index) => {
      try {
        validateCard(card);
        return true;
      } catch (error) {
        if (!reportCard) throw error;
        const reason = error instanceof Error && !(error instanceof TypeError) && error.message || "卡片资料或引用无效";
        reportCard(`${group.id}/${card?.id || "第" + (index + 1) + "张"}（${reason}）`);
        return false;
      }
    });
  }
  return book;
}

export function selectedNode(node: TreeNode, path: string, search: string) {
  if (node.path.includes("/stages/continuity/") && node.navigation_href) {
    if (node.navigation_href.startsWith("/seedance-inputs?")) {
      return path === "/seedance-inputs" && new URLSearchParams(search).get("scene") ===
        new URLSearchParams(node.navigation_href.split("?")[1]).get("scene");
    }
    if (node.path.includes("/continuity/shot-review/")) {
      const current = new URLSearchParams(search);
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return path === "/episode-preview" && current.get("view") === "shots" &&
        current.get("path")?.replace(/\/+$/, "") === target.get("path") &&
        (current.get("scene") ?? "s1") === target.get("scene") &&
        (current.get("part") ?? "") === (target.get("part") ?? "");
    }
    if (node.path.includes("/continuity/preview/")) {
      const current = new URLSearchParams(search);
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return path === "/episode-preview" && current.get("view") !== "shots" &&
        (current.get("audio") === "1") === (target.get("audio") === "1") &&
        current.get("path") === target.get("path");
    }
    if (node.navigation_href.startsWith("/asset-library?")) {
      if (path !== "/asset-library") return false;
      const params = new URLSearchParams(search);
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama", "category", "subject", "pack"].every(key => target.get(key) === params.get(key));
    }
    if (path !== "/drama") return false;
    const params = new URLSearchParams(search);
    if (node.path.includes("/continuity/library/fidelity/")) {
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama", "deck", "audit"].every(k => target.get(k) === params.get(k));
    }
    if (node.path.includes("/continuity/game")) return isCaptureSelection(node.navigation_href, params);
    if (node.path.includes("/continuity/library") && params.get("deck") === "library") {
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama", "deck", "kind", "space", "instance"].every(k => target.get(k) === params.get(k));
    }
    if (node.path.includes("/continuity/library/background/") && node.type==="file" && params.has("id") && node.path.includes("/camera/")) {
      const target=new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama","deck","id","instance"].every(k=>params.get(k)===target.get(k));
    }
    if (node.path.endsWith("/continuity/board")) {
      return !params.has("module") && !params.has("manage") && (params.get("deck") || "board") === "board"
        && params.get("drama") === node.path.split("/stages/")[0];
    }
  }
  return matchesNavigation(node.navigation_href, path, search);
}

export function reviewRedirect(path: string, search: string, books: Libraries) {
  const p = new URLSearchParams(search);
  const source = p.get("path")?.replace(/\/+$/, "");
  for (const [drama, book] of Object.entries(books)) {
    if (path === "/game-capture" && p.get("drama") === drama) {
      p.set("deck", "game");
      return "/drama?" + p;
    }
    if ((path === "/storyboard-preview" && source === book.episode)
      || (path === "/episode-preview" && source === book.preview)) {
      const cue: Record<string, string> = {};
      for (const k of ["scene", "shot", "focus"]) if (p.get(k)) cue[k] = p.get(k)!;
      return reviewHref(drama, "board", cue);
    }
  }
  return null;
}

export type AssetKind = "characters" | "props" | "background" | "other";
const categoryTitles: Record<AssetKind, string> = {
  characters: "人物资产", props: "道具资产", background: "场景背景", other: "其他资产",
};

function assetLibrary(drama: string, root: string, catalog?: AssetCatalog, book?: Continuity, status?: string): TreeNode {
  const home = registryHref(drama);
  const children: TreeNode[] = [];
  if (drama === "ai_videos/xianjian_retake") {
    const source = drama + "/2_世界观人设/";
    children.push({
      type: "directory", name: "制作指南与模板", path: root + "/guides",
      children: [
        { type: "file", name: "环境资产制作指南与模板", path: source + "环境资产并行制作_场景清单与会话模板.md" },
        { type: "file", name: "人物资产制作指南与模板", path: source + "人物资产并行制作_人物清单与会话模板.md" },
      ],
    });
  }
  if (!catalog) return {
    type: children.length ? "directory" : "file", children: children.length ? children : undefined,
    name: "1_资产库 · " + (status || "未登记"), path: root,
    lifetime: "persistent", navigation_href: home,
  };
  for (const [category, title] of Object.entries({
    "角色": "人物资产", "道具": "道具资产", "背景": "场景背景", "声音": "声音资产",
    "动作": "动作资产", "镜头": "镜头资产", "其他": "其他资产",
  })) {
    if (category === "背景") {
      const base = root + "/background";
      if (catalog.tree && catalog.sites.length) children.push(spaceTree(drama, base, catalog.tree, catalog.sites));
      else if (catalog.categories[category]) children.push({type: "file", name: title + " · 未登记空间",
        path: base, navigation_href: placeHref(drama)});
      continue;
    }
    const records = catalog.categories[category];
    if (!records?.length) continue;
    const path = root + "/" + category;
    const entries = records.map((record): TreeNode => {
      const row = path + "/" + record.id;
      const packs = record.packages.map((pack): TreeNode => ({
        type: "file", name: [pack.stage, pack.costume, pack.version].join(" · "), path: row + "/" + pack.id,
        navigation_href: registryHref(drama, category, record.id, pack.id),
      }));
      return {
        type: packs.length ? "directory" : "file", path: row, name: record.title + " · " + record.id,
        navigation_href: registryHref(drama, category, record.id), children: packs,
      };
    });
    // Bound the number of rendered rows even in multi-episode libraries.
    const folders: TreeNode[] = [];
    if (category === "镜头" && entries.length > 40) {
      const groups = new Map<string, TreeNode>();
      entries.forEach((entry, i) => {
        const [, part, scene] = /(?:^|_)(ep\d+)_(s\d+)(?:_|$)/i.exec(records[i].id) ?? [];
        const section = part?.toUpperCase() ?? "其他";
        const key = section + "/" + (scene?.toUpperCase() ?? String(Math.floor(i / 40) + 1));
        if (!groups.has(section)) {
          const folder: TreeNode = { type: "directory", path: path + "/groups/" + section, name: section, children: [] };
          groups.set(section, folder);
          folders.push(folder);
        }
        if (!groups.has(key)) {
          const folder: TreeNode = { type: "directory", path: path + "/groups/" + key, name: key.split("/")[1], children: [] };
          groups.set(key, folder);
          groups.get(section)!.children!.push(folder);
        }
        groups.get(key)!.children!.push(entry);
      });
    }
    const byNumber = (a: TreeNode, b: TreeNode) => a.name.localeCompare(b.name, "zh-CN", {numeric:true});
    folders.sort(byNumber);
    for (const folder of folders) folder.children!.sort(byNumber);
    children.push({type: "directory", name: title + " · " + records.length,
      path, navigation_href: registryHref(drama, category), children: folders.length ? folders : entries});
  }
  if (book?.fidelity?.length) children.push({
    type: "directory", name: "原作还原度", path: root + "/fidelity",
    children: book.fidelity.map(r => ({ type: "file", path: root + "/fidelity/" + r.id, name: r.title,
      navigation_href: reviewHref(drama, "fidelity", { audit: r.id }) })),
  });
  return { type: "directory", name: "1_资产库", path: root, lifetime: "persistent", navigation_href: home, children };
}

// A single production directory can be cut into several editorial episodes.
// Both modules use the same parts. Only individual scenes own shots.
export function episodeParts(book: Continuity) {
  const previews = book.scenePreviews ?? [];
  return [...new Set(previews.flatMap(s => s.part ? [s.part] : []))].map(id => {
    const entries = previews.filter(s => s.part === id);
    const reel = entries.find(s => s.id.includes("-"));
    return { id, title: reel?.title ?? "第 " + Number(id.slice(2)) + " 集", entries, reel,
      scenes: entries.filter(s => !s.id.includes("-")) };
  });
}

export function withContinuity(node: TreeNode, books: Libraries, captures: CaptureIndex = {},
  catalogs: Record<string, AssetCatalog> = {}, unavailable: ReadonlyMap<string, string> = new Map()): TreeNode {
  if (!node.children?.length) return node;
  const book = books[node.path];
  const root = node.path + "/stages/continuity";
  const library = () => assetLibrary(node.path, root + "/library", catalogs[node.path], book, unavailable.get(node.path));
  const isAsset = (child: TreeNode) => ["asset_library", "2_世界观人设", "assets", "characters", "background", "props", "equipment", "scenes"].includes(child.name);
  if (!book || node.branch) {
    if (node.is_drama) {
      if (node.branch) return node;
      const children = node.children.filter(c => !isAsset(c));
      const index = node.children.findIndex(isAsset);
      children.splice(index < 0 ? 0 : index, 0, library());
      return { ...node, children };
    }
    const children = node.children.filter(c => c.path !== "ai_videos/_internal")
      .map(c => withContinuity(c, books, captures, catalogs, unavailable));
    return children.length === node.children.length && children.every((c, i) => c === node.children![i]) ? node : { ...node, children };
  }
  const source = (name: string) => node.children!.find(c => c.name === name);
  const game = gameTree(node.path, root + "/game", captures[node.path]);
  const research = source("0_research");
  const filming = source("filming");
  const episode = book.episode.split("/").at(-1)!;
  const sceneLinks = (entries: SceneVideo[], section: "board" | "edit" | "source"): TreeNode[] =>
    entries.flatMap(scene => {
      const path = root + "/preview/" + section + "/" + scene.id;
      const link = (name: string, audio: boolean, suffix = ""): TreeNode => ({
        type: "file", lifetime: "persistent", path: path + suffix, name,
        navigation_href: "/episode-preview?" + new URLSearchParams({ path: scene.path, ...(audio ? {audio:"1"} : {}) }),
      });
      const pages = [link(scene.title, !!scene.audio)];
      if (scene.pairedAudio) pages.push(link(scene.pairedAudio, true, "/audio"));
      return pages;
    });
  const sourceNodes: TreeNode[] = [];
  const shotFolders = new Map<string, TreeNode>();
  for (const s of book.shotScenes ?? []) {
    const part = s.part ?? episode;
    const path = root + "/shot-review" + (s.part ? "/" + part : "");
    let folder = shotFolders.get(part);
    if (!folder) {
      const label = part === "extra" ? "未分集预演" : part.toUpperCase() + " · 逐场核对";
      folder = {type:"directory", name:label, path, lifetime:"persistent", children:[]};
      shotFolders.set(part,folder);
    }
    if (s.sourceScene) {
      const key=[node.path.split("/").at(-1),episode,part+"_"+s.id].join("/");
      folder.children!.push({type:"file",lifetime:"persistent",name:s.id.toUpperCase()+" · "+s.title,
        path:path+"/"+s.id,navigation_href:"/seedance-inputs?scene="+encodeURIComponent(key)});
      continue;
    }
    folder.children!.push({type:"file", lifetime:"persistent", name:s.id.toUpperCase()+" · "+s.title,
      path:path+"/"+s.id, navigation_href:shotsHref(book.episode,s.id,undefined,undefined,s.part)});
    const prefix=[node.path.split("/").at(-1),episode].join("/")+"/";
    const sceneKey = prefix+part+"_"+s.id;
    if (book.inputScenes?.includes(sceneKey)) {
      folder.children!.push({type:"file", lifetime:"persistent", name:s.id.toUpperCase()+" · Seedance 输入",
        path:path+"/"+s.id+"-inputs", navigation_href:"/seedance-inputs?scene="+encodeURIComponent(sceneKey)});
    }
  }
  const shotPages: TreeNode[] = [...shotFolders.values()];
  const collections = new Map<string, TreeNode[]>();
  for (const reel of book.sourceReels ?? []) {
    const label = reel.collection?.trim();
    const [entry] = sceneLinks([reel], "source");
    if (!label) {
      sourceNodes.push(entry);
      continue;
    }
    let children = collections.get(label);
    if (!children) {
      children = [];
      collections.set(label, children);
      sourceNodes.push({ type: "directory", path: root + "/source-reels/" + encodeURIComponent(label), name: label, children });
    }
    children.push(entry);
  }
  const previews = book.scenePreviews ?? [];
  const parts = episodeParts(book);
  const previewNodes: TreeNode[] = parts.map(part => {
    return { type: "directory", path: root + "/parts/" + part.id,
      name: part.title,
      children: sceneLinks(part.entries.map(s => s === part.reel
        ? { ...s, title: "整集预览 · " + s.id.toUpperCase().replace("-", "–") } : s), "board") };
  });
  const extra = sceneLinks(previews.filter(s => !s.part), "board");
  if (extra.length && parts.length) {
    previewNodes.push({ type: "directory", path: root + "/parts/collections", name: "跨场连看", children: extra });
  } else previewNodes.push(...extra);
  const modules: TreeNode[] = [
    ...shotPages,
    { type: "directory", path: root + "/research", name: "0_游戏素材与调研", children: [
      ...(book.sourceReels?.length ? [{ type: "directory" as const, path: root + "/source-reels",
        name: "实机连看与复战", children: sourceNodes }] : []),
      { ...game, name: book.title },
      ...(research ? [{ ...research, display_name: "调研文档", lifetime: undefined }] : []),
    ] },
    library(),
    ...node.children.filter(c => c.name === "story"),
    { type: "directory", path: filming?.path ?? root + "/filming", name: "3_影视改编", children: [
      { type: "file", path: root + "/board", name: parts.length ? "故事板与预览 · 全部场次" : "故事板与预览 · " + episode.toUpperCase(),
        navigation_href: reviewHref(node.path, "board") },
      ...previewNodes,
      ...(filming?.children ?? []).map(c => c.name === episode
        ? { ...c, display_name: (c.display_name || c.name) + " · 分镜资料" } : c),
    ] },
    ...node.children.filter(c => !isAsset(c) && !["0_research","game_capture","storyboards","story","filming"].includes(c.name))
      .map(c => c.name === "sound" && node.path === "ai_videos/xianjian_retake"
        ? { ...c, children: [{ type: "file" as const, path: root + "/music", name: "实机配乐 · 试听与选版",
          navigation_href: reviewHref(node.path, "music") }, ...c.children ?? []] }
        : c.name === "edit" && book.sceneCuts?.length
        ? { ...c, children: [
          ...(shotPages.length ? [{
            type: "file" as const, lifetime: "persistent" as const,
            path: root + "/episode-review", name: episode.toUpperCase() + " · 整集复盘",
            navigation_href: "/video-review/episodes/" + encodeURIComponent(node.path.split("/").at(-1)!) + "/" + encodeURIComponent(episode),
          }] : []),
          ...sceneLinks(book.sceneCuts, "edit"), ...c.children ?? [],
        ] }
        : c),
    { type: "file", path: root + "-tools", name: "剧目管理",
      navigation_href: "/drama?" + new URLSearchParams({ drama: node.path, manage: "1" }) },
  ];
  return { ...node, children: modules };
}

async function optionalBookFile(path: string) {
  try { return await fetchFile(path); }
  catch (error) {
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
}

// Camera, room and instance pages share one verified catalog throughout a visit.
export function assetCatalogTarget(pathname: string, params: URLSearchParams, drama: string): string {
  return pathname === "/drama" && (params.get("deck") === "library" || params.has("instance")) ? drama : "";
}

async function loadCatalog(path: string, signal: AbortSignal, full: boolean): Promise<AssetCatalog> {
  const drama = dramaKey(path);
  const params = new URLSearchParams({drama});
  if (!full) params.set("navigation", "true");
  const res = await fetch("/api/environment-tree?" + params, {cache:"no-store", signal});
  const data = await res.json().catch(() => null);
  if (!res.ok) throw Error(typeof data?.detail === "string" ? data.detail : "资产登记读取失败");
  if (data?.schemaVersion !== assetVersion || data.drama !== drama || (full && data.navigationOnly) ||
      !Array.isArray(data.sites) || !data.categories ||
      Object.values(data.categories).some(records => !Array.isArray(records) ||
        records.some(r => !r?.id || !Array.isArray(r.packages))) ||
      (data.sites.length > 0 && (!data.tree?.nodes || !Array.isArray(data.tree.passages)))) {
    throw Error("资产登记格式或剧目归属不符");
  }
  return data;
}

export function useContinuity(tree: TreeNode | null, fullCatalogPath = "", reviewTarget = "") {
  const [research, setResearch] = useState<ReadonlySet<string>>(() => new Set());
  const explore = useCallback((path: string) => {
    setResearch(prev => prev.has(path) ? prev : new Set(prev).add(path));
  }, []);
  const { paths, reviewPaths } = useMemo(() => {
    const names: string[] = [], reviews: string[] = [];
    function visit(node: TreeNode) {
      if (node.is_drama && node.branch && node.review_hint && !node.obsolete && node.path === reviewTarget) {
        names.push(node.path);
        reviews.push(node.path);
      } else if (node.is_drama && !node.branch && node.children?.length) {
        names.push(node.path);
        if (node.children.some(c => c.name === "game_capture")) reviews.push(node.path);
      } else node.children?.forEach(visit);
    }
    if (tree) visit(tree);
    return { paths: JSON.stringify(names), reviewPaths: JSON.stringify(reviews) };
  }, [tree, reviewTarget]);
  const [books, setBooks] = useState<Libraries>({});
  const [issues, setIssues] = useState<Record<string, string>>({});
  const [catalogs, setCatalogs] = useState<Record<string, AssetCatalog>>({});
  const [catalogErrors, setCatalogErrors] = useState<Record<string, string>>({});
  const [loaded, setLoaded] = useState("");
  const [revision, setRevision] = useState(0);
  const [catalogRevision, refreshCatalog] = useState(0);
  const [sceneRevision, refreshScenes] = useState(0);
  const refresh = useRef({ loading: false, queued: false });
  useFileChanges("ai_videos", changes => {
    const dramas: string[] = JSON.parse(paths);
    const affected = changes.filter(f => f === "*" || dramas.some(d => f.startsWith(d + "/")));
    const reset = affected.includes("*");
    if (reset || affected.some(f => dramas.some(d => f === d + "/2_世界观人设/_internal/continuity.json" ||
      f === d + "/2_世界观人设/_internal/review_navigation.json"))) setRevision(n => n + 1);
    if (reset || affected.some(f => /\/episodes\/[^/]+\/_internal\/scene_assets\.json$/.test(f))) refreshScenes(n => n + 1);
    // The navigation projection reads only the two registries. Frame renders
    // and Unity imports must not keep every open tab reloading the catalog.
    if (reset || affected.some(f => dramas.some(d => f === d + "/_internal/asset_registry.json" ||
      f === d + "/_internal/environment_spaces.json") ||
      (fullCatalogPath && f.startsWith(fullCatalogPath + "/2_世界观人设/")))) {
      if (refresh.current.loading) refresh.current.queued = true;
      else refreshCatalog(n => n + 1);
    }
  });
  // The registered asset tree and the optional review annotations have independent lifetimes.
  // Neither a broken annotation nor an unrelated drama can remove a registered package or space.
  useEffect(() => {
    const controller = new AbortController();
    const reviews: string[] = JSON.parse(reviewPaths);
    const problems: Record<string, string> = {};
    void Promise.all(reviews.map(async path => {
      try {
        const base = path + "/2_世界观人设/_internal/";
        const [file, links] = await Promise.all([
          optionalBookFile(base + "continuity.json"),
          optionalBookFile(base + "review_navigation.json"),
        ]);
        if (!file) throw Error("未找到 continuity.json");
        const rejected: string[] = [];
        const book = readBook(file.content, path, links?.content, message => rejected.push(message));
        if (rejected.length) problems[path] = "已隔离 " + rejected.length + " 张异常审看卡 · " + rejected.join("、");
        return [path, book] as const;
      } catch (error) {
        const reason = error instanceof Error && error.message || "资料格式有误";
        problems[path] = "审看资料读取失败。" + reason;
        return null;
      }
    })).then(rows => {
      if (controller.signal.aborted) return;
      setIssues(problems);
      const entries = rows.filter(row => row !== null);
      setBooks(Object.fromEntries(entries));
      setLoaded(reviewPaths);
    });
    return () => controller.abort();
  }, [reviewPaths, revision]);

  // Secondary navigation must not hold up the board or invalidate its source files.
  const [inputScenes, setInputScenes] = useState<string[]>([]);
  useEffect(() => {
    if (reviewPaths === "[]" || loaded !== reviewPaths) return;
    const controller = new AbortController();
    void fetch("/api/seedance-inputs?index_only=true", {signal: controller.signal})
      .then(res => res.ok ? res.json() : null).catch(() => null)
      .then(data => {
        if (!controller.signal.aborted) setInputScenes(Array.isArray(data?.scenes) ? data.scenes : []);
      });
    return () => controller.abort();
  }, [reviewPaths, loaded, sceneRevision]);
  const indexedBooks = useMemo(() => inputScenes.length ? Object.fromEntries(
    Object.entries(books).map(([path, book]) => [path, {...book, inputScenes}])) : books, [books, inputScenes]);

  useEffect(() => {
    const controller = new AbortController();
    const names: string[] = JSON.parse(paths);
    let pending = names.length;
    refresh.current = {loading: pending > 0, queued: false};
    function finish() {
      if (controller.signal.aborted || --pending > 0) return;
      refresh.current.loading = false;
      if (refresh.current.queued) refreshCatalog(n => n + 1);
    }
    for (const path of names) {
      void loadCatalog(path, controller.signal, path === fullCatalogPath).then(catalog => {
        if (controller.signal.aborted) return;
        setCatalogs(prev => ({ ...prev, [path]: catalog }));
        setCatalogErrors(prev => { const next = { ...prev }; delete next[path]; return next; });
      }, (error: unknown) => {
        if (controller.signal.aborted) return;
        setCatalogs(prev => { const next = { ...prev }; delete next[path]; return next; });
        setCatalogErrors(prev => ({ ...prev, [path]: error instanceof Error ? error.message : "资产登记读取失败" }));
      }).finally(finish);
    }
    return () => controller.abort();
  }, [paths, catalogRevision, fullCatalogPath]);

  const [captures, setCaptures] = useState<CaptureIndex>({});
  const remember = useCallback((drama: string, data: Capture) => {
    setCaptures(previous => {
      const entries = previous[drama];
      const prev = entries?.[data.scene.id];
      if (prev && prev.revision === data.revision && prev.casting?.folder === data.casting?.folder) return previous;
      return { ...previous, [drama]: { ...entries, [data.scene.id]: data } };
    });
  }, []);
  useEffect(() => {
    let live = true;
    for (const drama of Object.keys(books)) {
      if (!research.has(drama + "/stages/continuity/research")) continue;
      void fetchCapture(drama, null).then(async first => {
        if (!live) return;
        remember(drama, first);
        for (const scene of first.scenes) {
          if (!live) break;
          if (scene.id === first.scene.id) continue;
          const result = await fetchCapture(drama, scene.id).catch(() => null);
          if (live && result) remember(drama, result);
        }
      }).catch(() => { /* The game entry remains available with its own retry button. */ });
    }
    return () => { live = false; };
  }, [books, research, remember]);
  const navigation = useMemo(() => {
    const unavailable = new Map<string, string>();
    for (const path of JSON.parse(paths) as string[]) {
      const error = catalogErrors[path];
      unavailable.set(path, error ? (error.includes("尚未登记") ? "未登记" : "读取失败") : "正在读取");
    }
    return tree && withContinuity(tree, indexedBooks, captures, catalogs, unavailable);
  }, [tree, indexedBooks, captures, catalogs, paths, catalogErrors]);
  return { navigation, books: indexedBooks, catalogs, catalogErrors, remember, explore, issues, retry: () => {
    setRevision(n => n + 1);
    refreshCatalog(n => n + 1);
    refreshScenes(n => n + 1);
  },
    ready: !!tree && loaded === reviewPaths };
}
