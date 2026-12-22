import { useCallback, useEffect, useMemo, useState } from "react";
import { matchesNavigation } from "./globalWorkflow";
import { gameTree, isCaptureSelection, reviewHref, type CaptureIndex } from "./reviewNavigation";
import { fetchCapture, type Capture } from "./gameCapture";
import { loadAssetOverview, type AssetOverview } from "./assetOverview";
import { useFileChanges } from "./fileEvents";
import { fetchFile } from "../api";
import type { TreeNode } from "../types";

interface Visual { label: string; path: string; target?: string }
interface Audition extends Visual { seconds: number; text: string }
export interface CastSample extends Visual { code: string; paired: string; duration: number }
export interface VoiceTest { chosen?: string; line: string; reply: string; baseline: CastSample; takes: CastSample[] }
export interface AssetCard {
  studies?: { title: string; note: string; groups: { label: string; pictures: Visual[] }[] };
  origins?: string[]; latest?: string; voiceTest?: VoiceTest;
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
interface SceneVideo { audio?: boolean; id: string; title: string; path: string; part?: string; collection?: string }
export interface Continuity {
  title: string; episode: string; preview: string;
  frameThumbs?: Record<string, { path: string; mtime: number }>;
  sourceReels?: SceneVideo[];
  scenePreviews?: SceneVideo[];
  sceneCuts?: SceneVideo[];
  groups: { name: string; kind?: AssetKind; id: string; cards: AssetCard[] }[];
}
type Libraries = Record<string, Continuity>;
// A direct link to an existing card can render while the full library is indexed.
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
  episode: string;
  frameThumbs?: Continuity["frameThumbs"];
  sourceReels?: SceneVideo[];
  scenePreviews: SceneVideo[];
  sceneCuts: SceneVideo[];
  casting?: Record<string, NonNullable<AssetCard["casting"]>>;
}

export function readBook(text: string, drama: string, navigation?: string): Continuity {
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
    book.scenePreviews = links.scenePreviews;
    book.sceneCuts = links.sceneCuts;
    book.sourceReels = links.sourceReels ?? book.sourceReels;
    book.frameThumbs = links.frameThumbs;
    const cards = book.groups.flatMap(g => g.cards);
    for (const [id, casting] of Object.entries(links.casting ?? {})) {
      const card = cards.find(c => c.id === id);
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
        : /^s[1-9]\d*(?:-s[1-9]\d*)?$/.test(scene.id);
      if (!validId || !scene.title.trim() || sceneIds.has(scene.id) ||
          (scene.collection !== undefined && (!source || typeof scene.collection !== "string" || !scene.collection.trim())) ||
          !scene.path.startsWith(prefix) || !/^[a-zA-Z0-9_-]+$/.test(scene.path.slice(prefix.length)) ||
          (scene.part !== undefined && !/^ep0*[1-9]\d*$/.test(scene.part)) ||
          scenePaths.has(scene.path)) throw Error("场次视频路径或编号无效");
      sceneIds.add(scene.id);
      scenePaths.add(scene.path);
    }
  }
  const folders = new Set<string>();
  for (const group of book.groups) {
    if (group.kind && !Object.prototype.hasOwnProperty.call(categoryTitles, group.kind)) throw Error();
    if (!group.cards.length || !/^[a-z0-9-]+$/.test(group.id)) throw Error();
    for (const card of group.cards) {
      const studies = card.studies;
      if (studies && (!studies.title.trim() || !studies.note.trim() || !studies.groups.length ||
          new Set(studies.groups.map(g => g.label)).size !== studies.groups.length ||
          !studies.groups.every(g => g.label.trim() && g.pictures.length &&
            g.pictures.every(v => v.label.trim() && local(v.path) && /\.(png|jpe?g|webp)$/i.test(v.path))))) {
        throw Error("人物对照图缺少分组或引用了无效图片");
      }
      if (!/^[a-z0-9-]+$/.test(card.id) || ids.has(card.id) || !card.images.length ||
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
      for (const folder of card.origins ?? []) {
        if (folders.has(folder) || !local(folder) || !folder.startsWith(drama + "/2_世界观人设/" + group.kind + "/")) throw Error();
        folders.add(folder);
      }
      delete card.latest;
      ids.add(card.id);
    }
  }
  return book;
}

export function selectedNode(node: TreeNode, path: string, search: string) {
  if (node.path.includes("/stages/continuity/") && node.navigation_href) {
    if (node.path.includes("/continuity/preview/")) {
      const current = new URLSearchParams(search);
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return path === "/episode-preview" && current.get("audio") !== "1" &&
        current.get("path") === target.get("path");
    }
    if (path !== "/drama") return false;
    const params = new URLSearchParams(search);
    if (node.path.includes("/continuity/game")) return isCaptureSelection(node.navigation_href, params);
    if (node.path.includes("/continuity/library") && params.get("deck") === "library") {
      const target = new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama", "deck", "kind", "group"].every(k => target.get(k) === params.get(k));
    }
    if (node.path.endsWith("/continuity/board")) {
      return !params.has("module") && !params.has("manage") && (params.get("deck") || "board") === "board"
        && params.get("drama") === node.path.split("/stages/")[0];
    }
  }
  return matchesNavigation(node.navigation_href, path, search);
}

export function legacyReview(path: string, search: string, books: Libraries) {
  const p = new URLSearchParams(search);
  const source = p.get("path")?.replace(/\/+$/, "");
  for (const [drama, book] of Object.entries(books)) {
    if ((path === "/assets" || path === "/characters") && p.get("drama") === drama && !p.has("library")) {
      const original = p.get("open");
      if (original) {
        for (const group of book.groups) {
          const card = group.cards.find(c => c.origins?.includes(original));
          if (card) return cardHref(drama, group.id, card.id);
        }
      }
      return reviewHref(drama, "library", path === "/characters" ? { kind: "characters" } : {});
    }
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

export function assetSections(book: Continuity) {
  return (Object.keys(categoryTitles) as AssetKind[]).flatMap(kind => {
    const groups = book.groups.filter(g => (g.kind ?? "other") === kind);
    const total = groups.reduce((n, group) => n + group.cards.length, 0);
    return total ? [{ kind, title: categoryTitles[kind], total, groups }] : [];
  });
}

function assetLibrary(drama: string, root: string, book: Continuity): TreeNode {
  const children: TreeNode[] = assetSections(book).map(({ kind, title, groups, total }) => {
    const base = root + "/" + kind;
    const rows = groups.map(group => {
      const path = base + "/" + group.id;
      const children = group.cards.map((card): TreeNode => ({
        type: "file", path: path + "/" + card.id, name: card.name,
        navigation_href: cardHref(drama, group.id, card.id),
      }));
      const branch: TreeNode = {
        type: "directory", name: group.name + " · " + group.cards.length, path, children,
        navigation_href: reviewHref(drama, "library", { kind, group: group.id }),
      };
      return branch;
    });
    return {
      type: "directory", name: title + " · " + total, path: base, navigation_href: reviewHref(drama, "library", { kind }),
      children: rows.length === 1 ? rows[0].children : rows,
    };
  });
  return { type: "directory", name: "1_资产库", path: root, navigation_href: reviewHref(drama, "library"), children };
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

function withFramePrompts(node: TreeNode, drama: string, episode: string, book: Continuity,
  parts: ReturnType<typeof episodeParts>, filming?: TreeNode): TreeNode {
  if (node.name !== "prompts") return node;
  const root = drama + "/stages/continuity/frames";
  const scenes = filming?.children?.find(c => c.name === episode)?.children ?? [];
  const branches = scenes.filter(c => /^s\d+$/.test(c.name)).map((scene): TreeNode => ({
    name: scene.display_name || scene.name, type: "directory", path: root + "/" + scene.name,
    children: scene.children?.filter(t => /^st\d+$/.test(t.name)).map(t => ({
      name: t.name, type: "file", path: root + "/" + scene.name + "/" + t.name,
      navigation_href: reviewHref(drama, "frames", { scene: scene.name, shot: t.name }),
    })),
  })).filter(scene => scene.children?.length);
  if (!branches.length) return node;
  if (parts.some(part => part.scenes.length)) {
    const production = node.children?.find(c => c.name === episode);
    const frameScenes = new Map(branches.map(scene => [scene.path.split("/").at(-1)!, scene]));
    const compiled = new Map((production?.children ?? []).filter(c => /^s\d+$/.test(c.name)).map(c => [c.name, c]));
    const grouped: TreeNode[] = [];
    for (const part of parts) {
      const children: TreeNode[] = [];
      for (const scene of part.scenes) {
        const frame = frameScenes.get(scene.id);
        if (!frame) continue;
        const video = compiled.get(scene.id);
        const status = book.sceneCuts?.some(c => c.id === scene.id) ? "已剪辑" : video ? "已编译" : "待编译";
        children.push({
          ...frame, name: scene.id, display_name: scene.title.replace(/ · 分镜预览$/, "") + " · " + status,
          navigation_href: reviewHref(drama, "frames", { scene: scene.id }),
          children: [
            ...(video ? [{ ...video, display_name: "视频编译与出片" }] : []),
            ...frame.children ?? [],
          ],
        });
        frameScenes.delete(scene.id);
        compiled.delete(scene.id);
      }
      if (children.length) grouped.push({ type: "directory", name: part.id, display_name: part.title,
        path: root + "/parts/" + part.id, navigation_href: reviewHref(drama, "frames", { part: part.id }), children });
    }
    if (grouped.length) {
      if (frameScenes.size) grouped.push({ type: "directory", name: "未分集 · 画面提示词",
        path: root + "/unassigned", children: [...frameScenes.values()] });
      // Preserve the source compilations, decision files and any episodes outside the cut.
      const rest = production?.children?.filter(c => !/^s\d+$/.test(c.name) || compiled.has(c.name)) ?? [];
      return { ...node, children: [...grouped,
        ...(production && rest.length ? [{ ...production, display_name: "其他编译资料", children: rest }] : []),
        ...node.children?.filter(c => c.name !== episode) ?? [],
      ] };
    }
  }
  return { ...node, children: [
    { type: "directory", path: root, name: episode.toUpperCase() + " · 画面提示词", children: branches },
    ...(node.children ?? []).map(c => c.name === episode
      ? { ...c, display_name: episode.toUpperCase() + " · 视频编译" } : c),
  ] };
}

export function withContinuity(node: TreeNode, books: Libraries, captures: CaptureIndex = {}): TreeNode {
  if (!node.children?.length) return node;
  const book = books[node.path];
  if (!book) {
    if (node.is_drama) return node;
    const children = node.children.filter(c => c.path !== "ai_videos/_internal").map(c => withContinuity(c, books, captures));
    return children.length === node.children.length && children.every((c, i) => c === node.children![i]) ? node : { ...node, children };
  }
  const root = node.path + "/stages/continuity";
  const source = (name: string) => node.children!.find(c => c.name === name);
  const game = gameTree(node.path, root + "/game", captures[node.path]);
  const research = source("0_research");
  const filming = source("filming");
  const episode = book.episode.split("/").at(-1)!;
  const sceneLinks = (entries: SceneVideo[], section: "board" | "edit" | "source"): TreeNode[] =>
    entries.map(scene => ({
      type: "file", path: root + "/preview/" + section + "/" + scene.id, name: scene.title,
      navigation_href: "/episode-preview?" + new URLSearchParams({ path: scene.path, ...(scene.audio ? {audio:"1"} : {}) }),
    }));
  const sourceNodes: TreeNode[] = [];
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
    { type: "directory", path: root + "/research", name: "0_游戏素材与调研", children: [
      ...(book.sourceReels?.length ? [{ type: "directory" as const, path: root + "/source-reels",
        name: "实机连看与复战", children: sourceNodes }] : []),
      { ...game, name: book.title },
      ...(research ? [{ ...research, display_name: "调研文档", lifetime: undefined }] : []),
    ] },
    assetLibrary(node.path, root + "/library", book),
    ...node.children.filter(c => c.name === "story"),
    { type: "directory", path: filming?.path ?? root + "/filming", name: "3_影视改编", children: [
      { type: "file", path: root + "/board", name: parts.length ? "故事板与预览 · 全部场次" : "故事板与预览 · " + episode.toUpperCase(),
        navigation_href: reviewHref(node.path, "board") },
      ...previewNodes,
      ...(filming?.children ?? []).map(c => c.name === episode
        ? { ...c, display_name: (c.display_name || c.name) + " · 分镜资料" } : c),
    ] },
    ...node.children.filter(c => !["0_research","game_capture","2_世界观人设","storyboards","story","filming"].includes(c.name))
      .map(c => c.name === "sound" && node.path === "ai_videos/xianjian_retake"
        ? { ...c, children: [{ type: "file" as const, path: root + "/music", name: "实机配乐 · 试听与选版",
          navigation_href: reviewHref(node.path, "music") }, ...c.children ?? []] }
        : c.name === "edit" && book.sceneCuts?.length
        ? { ...c, children: [...sceneLinks(book.sceneCuts, "edit"), ...c.children ?? []] }
        : withFramePrompts(c, node.path, episode, book, parts, filming)),
    { type: "file", path: root + "-tools", name: "剧目管理",
      navigation_href: "/drama?" + new URLSearchParams({ drama: node.path, manage: "1" }) },
  ];
  return { ...node, children: modules };
}

/** The live asset inventory and the story's annotations share the same folders.
 * Multiple old angles can belong to a single scene. Keep new folders visible before annotation. */
export function mergeInventory(book: Continuity, inventory: AssetOverview): Continuity {
  const groups = book.groups.map(g => ({ ...g, cards: g.cards.map(c => ({ ...c })) }));
  for (const { kind, groups: roots } of inventory.sections) {
    const same = groups.filter(g => g.kind === kind);
    const rows = same.flatMap(g => g.cards);
    const incoming: AssetCard[] = [];
    for (const tile of roots.flatMap(g => g.tiles)) {
      const card = rows.find(c => c.origins?.includes(tile.path)) ?? rows.find(c =>
        c.id === tile.key || c.images.some(i => i.path.startsWith(tile.path + "/")) ||
        (!c.origins && c.name === tile.folder.replace(/^[a-z]+[0-9]+_/, "")));
      if (card) {
        if (!card.origins?.includes(tile.path)) card.origins = [...card.origins ?? [], tile.path];
        if (kind === "characters" && tile.videos.length) card.latest = tile.videos[0];
        continue;
      }
      incoming.push({ id: "folder-" + tile.key, name: tile.name || tile.folder, role: tile.key,
        origins: [tile.path], latest: tile.videos[0], summary: tile.title, evidence: "",
        images: tile.images.map((path, i) => ({ path, label: "原图 " + (i + 1) })),
        sources: [], related: [], shots: [] });
    }
    if (incoming.length) {
      if (same.length === 1) same[0].cards.push(...incoming);
      else groups.push({ kind, name: "新收录", id: kind + "-new", cards: incoming });
    }
  }
  return { ...book, groups };
}

// A capture-enabled drama may opt in by supplying its own local continuity document.
export function useContinuity(tree: TreeNode | null, assetTarget: string) {
  const [libraries, setLibraries] = useState<ReadonlySet<string>>(() => new Set());
  const [research, setResearch] = useState<ReadonlySet<string>>(() => new Set());
  const explore = useCallback((path: string) => {
    const update = path.endsWith("/library") ? setLibraries : setResearch;
    update(prev => prev.has(path) ? prev : new Set(prev).add(path));
  }, []);
  useEffect(() => {
    if (assetTarget) explore(assetTarget + "/stages/continuity/library");
  }, [assetTarget, explore]);
  const paths = useMemo(() => {
    const names: string[] = [];
    function visit(node: TreeNode) {
      if (node.is_drama && node.children?.some(c => c.name === "game_capture")) names.push(node.path);
      else node.children?.forEach(visit);
    }
    if (tree) visit(tree);
    return JSON.stringify(names);
  }, [tree]);
  const [annotations, setAnnotations] = useState<Libraries>({});
  const [inventory, setInventory] = useState<Record<string, { source: Continuity; book: Continuity }>>({});
  const [loaded, setLoaded] = useState("");
  const [revision, setRevision] = useState(0);
  useFileChanges("ai_videos", changes => {
    const dramas: string[] = JSON.parse(paths);
    if (changes.some(file => file === "*" || dramas.some(d => file.startsWith(d + "/2_世界观人设/")))) {
      setRevision(n => n + 1);
    }
  });
  useEffect(() => {
    let live = true;
    const names: string[] = JSON.parse(paths);
    void Promise.all(names.map(async path => {
      try {
        const base = path + "/2_世界观人设/_internal/";
        const [file, links] = await Promise.all([
          fetchFile(base + "continuity.json"),
          fetchFile(base + "review_navigation.json").catch(() => null),
        ]);
        const book = readBook(file.content, path, links?.content);
        return [path, book] as const;
      } catch { return null; }
    })).then(rows => {
      if (live) { setAnnotations(Object.fromEntries(rows.filter(row => row !== null))); setLoaded(paths); }
    });
    return () => { live = false; };
  }, [paths, revision]);

  // Only the asset library needs a live folder inventory. Keep the annotations
  // usable for playback, and enrich them once per opened library and revision.
  useEffect(() => {
    let live = true;
    for (const [path, source] of Object.entries(annotations)) {
      if (!libraries.has(path + "/stages/continuity/library")) continue;
      void loadAssetOverview(path).then(data => mergeInventory(source, data)).catch(() => source).then(book => {
        if (live) setInventory(prev => ({ ...prev, [path]: { source, book } }));
      });
    }
    return () => { live = false; };
  }, [annotations, libraries]);
  const books = useMemo(() => Object.fromEntries(Object.entries(annotations).map(([path, source]) =>
    [path, inventory[path]?.source === source ? inventory[path].book : source])), [annotations, inventory]);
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
    for (const drama of Object.keys(annotations)) {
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
  }, [annotations, research, remember]);
  const navigation = useMemo(() => tree && withContinuity(tree, books, captures), [tree, books, captures]);
  const inventoryReady = !annotations[assetTarget] || inventory[assetTarget]?.source === annotations[assetTarget];
  return { navigation, books, remember, explore, ready: !!tree && loaded === paths && inventoryReady };
}
