import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it } from "vitest";
import { ProductionCards } from "../src/components/ProductionCards";
import { gameReviewHref, gameTree } from "../src/lib/reviewNavigation";
import type { Capture } from "../src/lib/gameCapture";
import { cardHref, hasPublishedCard, type AssetCatalog, reviewRedirect, readBook, selectedNode, withContinuity, type Continuity } from "../src/lib/continuity";
import type { TreeNode } from "../src/types";

afterEach(cleanup);
it("recognizes only an explicit annotated card in the selected review group", () => {
  const target = new URLSearchParams({ deck: "cast", id: "c2" });
  expect(hasPublishedCard(doc, target)).toBe(true);
  expect(hasPublishedCard(undefined, target)).toBe(false);
  for (const url of ["deck=cast", "deck=cast&id=unknown", "deck=other&id=c2", "deck=library", "id=c2"]) {
    expect(hasPublishedCard(doc, new URLSearchParams(url))).toBe(false);
  }
});
it("keeps alternative expressions separate from the approved portrait gallery", () => {
  const book = structuredClone(doc);
  const c = book.groups[0].cards[0];
  c.studies = { title: "试妆对照", note: "同一演员", groups: [
    { label: "正脸", pictures: [{ path: drama + "/a.png", label: "甲正面" }] },
    { label: "侧脸", pictures: [{ path: drama + "/b.png", label: "甲侧面" }] },
  ] };
  const checked = readBook(JSON.stringify(book), drama);
  expect(checked.groups[0].cards[0].images).toEqual(doc.groups[0].cards[0].images);
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", c.id)]}>
    <ProductionCards drama={drama} book={checked} />
  </MemoryRouter>);
  expect(screen.getByAltText("甲正面")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "侧脸" }));
  expect(screen.getByAltText("甲侧面")).toBeInTheDocument();
  expect(screen.queryByAltText("甲正面")).toBeNull();
  expect(screen.getByText(/未加入生成包/)).toBeInTheDocument();
  c.studies.groups[1].pictures[0].path = drama + "/../other/b.png";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});
const drama = "ai_videos/test";
const film = drama + "/episodes/ep01";
const label = "掌柜";
const photo = { label: "正面", path: drama + "/front.png" };
const sample = { label: "A", path: drama + "/take.mp3", text: "请进", paired: drama + "/pair.mp3" };
const doc: Continuity = {
  title: "第一关", episode: film, preview: film + "/previews/one",
  groups: [{ id: "cast", kind: "characters", name: "人物", cards: [{
    id: "c2", name: label, role: "店主", summary: "低髻", evidence: "立绘",
    audio: [sample], duet: { title: "对戏", image: photo.path, lines: ["我回来啦"] },
    images: [photo, { label: "背面", path: drama + "/back.png" }], related: [],
    sources: [{ label: "对照", path: drama + "/raw.png" }],
    shots: [{ scene: "s2", shot: "st1", title: "初遇", image: photo.path }],
  }] }],
};
const tree: TreeNode = { name: "test", path: drama, type: "directory", is_drama: true,
  children: [{ type: "file", name: "game_capture", path: drama + "/stages/game_capture" }] };

const catalog: AssetCatalog = { schemaVersion: "drama-assets/v2", drama: "test", sites: [], tree: null,
  categories: { "角色": [{id: "c2", title: "掌柜", packages: [{id:"pack2",stage:"青年", costume:"常服",version:"02"}]}] } };
it("rejects a stale camera link instead of guessing a new deck", async () => {
  const photoCard = (id: string, name: string) => ({
    id, name, role: "外景", summary: "", evidence: "", images: [photo], sources: [], related: [], shots: [],
  });
  const book: Continuity = { ...doc, groups: [
    { id: "street", kind: "background", name: "街巷", cards: [photoCard("well", "井边民居")] },
    { id: "moon", kind: "background", name: "水月宫", cards: [photoCard("gate", "正门"), photoCard("palace", "主供殿")] },
  ] };
  render(<MemoryRouter initialEntries={[cardHref(drama, "street", "palace")]}>
    <ProductionCards drama={drama} book={book} />
  </MemoryRouter>);
  expect(await screen.findByRole("alert")).toHaveTextContent("未找到匹配的实例和机位");
  expect(screen.queryByText("井边民居")).toBeNull();
});

it("opens the original recording at each reference frame without leaving the card", () => {
  const book = structuredClone(doc);
  const path = film + "/previews/game_arc_3";
  const video = path + "/game.mp4";
  book.sourceReels = [{ id: "g3", title: "实机", path }];
  book.groups[0].cards[0].sources = [3, 15].map(time => ({
    label: "画面" + time, path: drama + "/" + time + ".png", replay: { video, time },
  }));
  const load = () => readBook(JSON.stringify(book), drama);
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={load()} />
  </MemoryRouter>);
  expect(screen.queryByLabelText("实机回看 画面3")).toBeNull();
  fireEvent.click(screen.getByText("从此处回看实机"));
  for (const t of [3, 15]) {
    fireEvent.click(screen.getByRole("button", { name: "画面" + t }));
    const player = screen.getByLabelText("实机回看 画面" + t) as HTMLVideoElement;
    fireEvent.loadedMetadata(player);
    expect(player.currentTime).toBe(t);
  }
  fireEvent.click(screen.getByText("返回实机截图"));
  expect(screen.getByAltText("画面15")).toBeTruthy();
  book.groups[0].cards[0].sources[0].replay!.video = drama + "/other.mp4";
  expect(load).toThrow();
});

it("shows the selected screen test on the original card and keeps the earlier take for comparison", () => {
  const book = structuredClone(doc);
  const actor = book.groups[0].cards[0];
  const root = drama + "/2_世界观人设/characters/c2_掌柜";
  actor.origins = [root];
  actor.previousAudition = { label: "旧试镜", path: root + "/old.mp4", seconds: 5, text: "来啦" };
  actor.audition = { label: "新试镜", path: root + "/new.mp4", seconds: 7, text: "请进" };
  actor.images.unshift({ label: "新三视图", path: root + "/views.png" });
  actor.screenTestAudio = root + "/new.mp3";
  actor.lines = [{ text: "请进", scene: "s5", shot: "st2", audio: root + "/welcome.wav" }];
  const takes = ["V1", "V2", "V3"].map(label => ({ label, path: root + "/" + label + ".mp3" }));
  actor.voiceOptions = { text: "请进", playlist: root + "/all.mp3", takes };
  const links = { episode: film, scenePreviews: [], sceneCuts: [],
    casting: { c2: { scene: "G003", character: "c2_掌柜", label: "试镜照" } } };
  const load = () => readBook(JSON.stringify(book), drama, JSON.stringify(links));
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", actor.id)]}>
    <ProductionCards drama={drama} book={load()} />
  </MemoryRouter>);
  expect(screen.getByLabelText("掌柜试镜").getAttribute("src")).toContain("new.mp4");
  expect(screen.getByLabelText("定妆同期声").getAttribute("src")).toContain("new.mp3");
  expect(screen.getByAltText("新三视图")).toBeTruthy();
  expect(screen.getByLabelText("掌柜旧版试镜").closest("details")?.open).toBe(false);
  expect(screen.getByLabelText("掌柜 s5 st2").getAttribute("src")).toContain("welcome.wav");
  expect(screen.getByLabelText("候选声线").querySelectorAll("audio")).toHaveLength(4);
  expect(screen.getByLabelText("按顺序连听").getAttribute("src")).toContain("all.mp3");
  for (const t of takes) expect(screen.getByLabelText(t.label).closest("details")).toBeNull();
  takes[0].path = root + "/../foreign.mp3";
  expect(load).toThrow();
  takes[0].path = root + "2/foreign.mp3";
  expect(load).toThrow();
});

it("links casting to the character's gallery while retaining the original views", () => {
  const book = structuredClone(doc);
  const actor = book.groups[0].cards[0];
  actor.origins = [drama + "/2_世界观人设/characters/c2_掌柜"];
  actor.casting = { scene: "G003", character: "c2_掌柜", label: "新试镜" };
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", actor.id)]}>
    <ProductionCards drama={drama} book={readBook(JSON.stringify(book), drama)} />
  </MemoryRouter>);
  const target = new URL(screen.getByRole("link", { name: "新试镜" }).getAttribute("href")!, "http://test");
  expect(Object.fromEntries(target.searchParams)).toEqual({ drama, deck: "game", scene: "G003", view: "casting", who: "c2_掌柜" });
  expect(screen.getByAltText("正面")).toBeTruthy();
  actor.casting.character = "c6_醉道士";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});

it("keeps source reels in research, highlights direct links and rejects ambiguous media", () => {
  const reel = { id: "g1", title: "复战", path: film + "/previews/replay" };
  const links = { episode: film, scenePreviews: [], sceneCuts: [], sourceReels: [reel] };
  const load = () => readBook(JSON.stringify(doc), drama, JSON.stringify(links));
  const modules = withContinuity(tree, { [drama]: load() }).children!;
  const folder = modules[0].children![0];
  expect(folder.name).toBe("实机连看与复战");
  expect(selectedNode(folder.children![0], "/episode-preview", "?path=" + reel.path)).toBe(true);
  expect(JSON.stringify(modules.slice(1))).not.toContain("复战");
  links.sourceReels.push({ ...reel, id: "g2" });
  expect(load).toThrow();
  links.sourceReels = [{ ...reel, id: "s1" }];
  expect(load).toThrow();
});

it("groups source reels by collection while keeping old direct links and selected paths", () => {
  const sourceReels = [
    { id: "g5", title: "连看", path: film + "/previews/all" },
    { id: "g1", title: "桥头", path: film + "/previews/bridge", collection: "分章剪辑" },
    { id: "g2", title: "拆招", path: film + "/previews/move", collection: "战斗" },
    { id: "g3", title: "山道", path: film + "/previews/path", collection: "分章剪辑" },
  ];
  const load = () => readBook(JSON.stringify({ ...doc, sourceReels }), drama);
  const root = withContinuity(tree, { [drama]: load() }).children![0].children![0];
  expect(root.children!.map(n => n.name)).toEqual(["连看", "分章剪辑", "战斗"]);
  const cuts = root.children![1].children!;
  expect(cuts.map(n => n.name)).toEqual(["桥头", "山道"]);
  expect(selectedNode(cuts[1], "/episode-preview", "?path=" + sourceReels[3].path)).toBe(true);
  sourceReels[1].collection = "  ";
  expect(load).toThrow();
});

it("groups episode videos with their own scenes and keeps cross-episode previews separate", () => {
  const scenePreviews = [
    { id: "s1-s6", title: "第 1 集 · 约定", path: film + "/previews/first", part: "ep01" },
    { id: "s6", title: "第六场", path: film + "/previews/s6", part: "ep01" },
    { id: "s7", title: "第七场", path: film + "/previews/s7", part: "ep02" },
    { id: "s5-s9", title: "连看", path: film + "/previews/both" },
  ];
  const load = () => readBook(JSON.stringify({ ...doc, scenePreviews }), drama);
  const menu = withContinuity(tree, { [drama]: load() }).children![2].children!;
  expect(menu.slice(1).map(n => n.name)).toEqual(["第 1 集 · 约定", "第 2 集", "跨场连看"]);
  expect(menu[1].children!.map(s => s.name)).toEqual(["整集预览 · S1–S6", "第六场"]);
  expect(selectedNode(menu[1].children![0], "/episode-preview", "?path=" + scenePreviews[0].path)).toBe(true);
  scenePreviews[0].part = "other";
  expect(load).toThrow();
});

it("keeps a linked storyboard selected in either picture view, separate from the film", () => {
  const path = film + "/previews/forest";
  const scenePreviews = [{ id: "s2-s3", title: "林间", path, audio: true }];
  const book = readBook(JSON.stringify({ ...doc, scenePreviews }), drama);
  const item = withContinuity(tree, { [drama]: book }).children![2].children![1];
  expect(selectedNode(item, "/episode-preview", "?path=" + path + "&audio=1&v=2")).toBe(true);
  expect(selectedNode(item, "/episode-preview", "?view=references&audio=1&path=" + path)).toBe(true);
  expect(selectedNode(item, "/episode-preview", "?path=" + path)).toBe(false);
});

it("links each scene under filming and selects only its video, including on a deep link", () => {
  const scenePreviews = ["s1", "s2", "s3", "s4"].map(id => ({
    id, title: id + " · 预览", path: film + "/previews/" + id + "_v1",
  }));
  const load = (scenes: typeof scenePreviews) => readBook(JSON.stringify({ ...doc, scenePreviews: scenes }), drama);
  const menu = withContinuity(tree, { [drama]: load(scenePreviews) }).children![2].children!;
  const nodes = menu.slice(1, 5);
  expect(nodes.map(n => n.name)).toEqual(scenePreviews.map(s => s.title));
  for (const [i, scene] of scenePreviews.entries()) {
    const link = new URL(nodes[i].navigation_href!, "http://test");
    expect(link.searchParams.get("path")).toBe(scene.path);
    expect(menu.filter(n => selectedNode(n, link.pathname, "?path=" + scene.path + "&shot=st3"))).toEqual([nodes[i]]);
    expect(selectedNode(nodes[i], link.pathname, link.search + "&audio=1")).toBe(false);
  }
  expect(() => load([scenePreviews[0], scenePreviews[0]])).toThrow();
  expect(() => load([{ ...scenePreviews[0], path: film + "/previews/../other" }])).toThrow();
});

it("allows a second cut for the same range without hiding the original or weakening storyboard IDs", () => {
  const original = { id: "s7-s9", title: "原剪", path: film + "/previews/old" };
  const revised = { id: "s7-s9-v2", title: "修订试剪", path: film + "/previews/new" };
  const read = (cuts: typeof original[], boards: typeof original[] = []) =>
    readBook(JSON.stringify({ ...doc, scenePreviews: boards, sceneCuts: cuts }), drama);
  expect(read([revised, original]).sceneCuts).toEqual([revised, original]);
  expect(() => read([revised, { ...original, id: revised.id }])).toThrow();
  expect(() => read([original], [revised])).toThrow();
  expect(() => read([{ ...revised, id: "s7-s9-v0" }])).toThrow();
  expect(() => read([{ ...revised, id: "s7-s9-v2/extra" }])).toThrow();
});

it("keeps S1's storyboard in filming and the rendered edit only in editing, preserving deep links", () => {
  const preview = { id: "s1", title: "S1 有声分镜", path: film + "/previews/s1_review_v1" };
  const cut = { id: "s1", title: "S1 正式剪辑", path: film + "/previews/s1_cut_v6" };
  const load = (cuts = [cut]) => readBook(JSON.stringify({ ...doc, scenePreviews: [preview], sceneCuts: cuts }), drama);
  const legacy = JSON.stringify({ ...doc, scenePreviews: [cut] });
  expect(readBook(legacy, drama).scenePreviews).toEqual([]);
  expect(readBook(legacy, drama).sceneCuts).toEqual([cut]);
  const links = { episode: film, scenePreviews: [preview], sceneCuts: [cut] };
  expect(readBook(legacy, drama, JSON.stringify(links))).toEqual(load());
  expect(() => readBook(legacy, drama, JSON.stringify({ ...links, episode: drama + "/episodes/ep02" }))).toThrow();
  expect(() => readBook(legacy, drama, JSON.stringify({ ...links, casting: { unknown: {} } }))).toThrow();
  const episode: TreeNode = { type: "directory", path: film + "/edit", name: "ep01" };
  const stages: TreeNode[] = ["filming", "prompts", "edit"].map(name => ({
    type: "directory", name, path: drama + "/stages/" + name, children: name === "edit" ? [episode] : [],
  }));
  const nav = withContinuity({ ...tree, children: stages }, { [drama]: load() }).children!;
  const filming = nav.find(n => n.name === "3_影视改编")!.children!;
  const edit = nav.find(n => n.name === "edit")!.children!;
  expect(filming.map(n => n.name)).toEqual(["故事板与预览 · EP01", preview.title]);
  expect(edit.map(n => n.name)).toEqual([cut.title, "ep01"]);
  expect(nav.find(n => n.name === "prompts")!.children).toEqual([]);
  expect(edit[0].path).not.toBe(filming[1].path);
  for (const [scene, item] of [[preview, filming[1]], [cut, edit[0]]] as const) {
    const search = "?path=" + scene.path + "&shot=st7";
    expect([...filming, ...edit].filter(n => selectedNode(n, "/episode-preview", search))).toEqual([item]);
  }
  expect(() => load([preview])).toThrow();
  expect(() => load([cut, { ...cut, path: cut.path + "_2" }])).toThrow();
  expect(() => load([{ ...cut, path: film + "/previews/../escape" }])).toThrow();
});

it("provides the same library regardless of review availability and selects the review reel separately", () => {
  expect(withContinuity(tree, {}, {}, {[drama]:catalog}).children![0].navigation_href).toBe("/asset-library?drama=test");
  const nav = withContinuity(tree, { [drama]: readBook(JSON.stringify(doc), drama) }, {}, {[drama]:catalog});
  const menu = nav.children![2].children!;
  expect(menu[0].name).toBe("故事板与预览 · EP01");
  const card = nav.children![1].children![0].children![0];
  expect(card.name).toBe(label + " · c2");
  expect(card.navigation_href).toContain("subject=c2");
  const url = new URL(menu[0].navigation_href!, "http://test");
  expect(selectedNode(menu[0], url.pathname, url.search + "&scene=s2&shot=st1")).toBe(true);
  expect(selectedNode(card, url.pathname, url.search)).toBe(false);
  expect(tree.children).toHaveLength(1);
});
it("keeps one review route for old game, board and audio links, without redirecting other episodes", () => {
  const books = { [drama]: doc };
  expect(reviewRedirect("/storyboard-preview", "?path=" + film, books)).toBe(reviewRedirect("/episode-preview", "?path=" + doc.preview + "&audio=1&screen=1", books));
  expect(reviewRedirect("/episode-preview", "?path=" + doc.preview + "&scene=s2&shot=st1", books)).toContain("deck=board&scene=s2&shot=st1");
  expect(reviewRedirect("/episode-preview", "?path=" + film + "&audio=1", books)).toBeNull();
  const source = "?drama=" + drama + "&scene=G002&category=motion&item=r01%2Fjump&at=700";
  expect(reviewRedirect("/game-capture", source, books)).toBe(gameReviewHref("/game-capture" + source));
});
it("shows only the selected game leaf even when scene and category also match", () => {
  const data = { scene: { id: "G002" }, scenes: [{ id: "G002", title: "客栈" }],
    checks: [{ id: "lines", label: "台词", kind: "dialogue", views: [] }],
    samples: [], items: [{ id: "r01/1", category: "lines", title: "初遇", kind: "dialogue", speaker: "掌柜", text: "来啦" }] } as unknown as Capture;
  const node = gameTree(drama, drama + "/stages/continuity/game", { G002: data });
  const scene = node.children![0], group = scene.children![0], item = group.children![0];
  const search = new URL(item.navigation_href!, "http://test").search;
  expect([scene, group, item].map(n => selectedNode(n, "/drama", search))).toEqual([false, false, true]);
  expect(selectedNode(item, "/drama", search.replace("G002", "G001"))).toBe(false);
});
it("nests individual lines under the speaker and keeps that filter while paging", () => {
  const data = { scenes: [{ id: "G002", title: "客栈" }],
    checks: [{ id: "lines", label: "台词", kind: "dialogue", views: [] }],
    samples: [], items: ["掌柜", "客人", "掌柜"].map((speaker, i) => ({
      speaker, id: "r01/" + i, text: "台词" + i, category: "lines", kind: "dialogue",
    })) } as unknown as Capture;
  const group = gameTree(drama, drama + "/stages/continuity/game", { G002: data }).children![0].children![0];
  const owner = group.children![0];
  expect(owner.children!.map(n => n.name)).toEqual(["台词0", "台词2"]);
  const link = new URL(owner.children![0].navigation_href!, "http://test");
  expect(link.searchParams.get("who")).toBe("掌柜");
  expect(selectedNode(owner, "/drama", link.search)).toBe(false);
  expect(selectedNode(owner.children![0], "/drama", link.search)).toBe(true);
});
it("preserves the numbered workflow with one board inside filming and a single asset library", () => {
  const alias = (name: string) => ({ name, path: drama + "/" + name, type: "directory" as const });
  const nav = withContinuity({ ...tree, children: [...tree.children!, ...["0_research","2_世界观人设","storyboards","story","filming","prompts","edit","sound","delivery"].map(alias)] },
    { [drama]: doc }, {}, { [drama]: catalog });
  expect(nav.children!.map(n => n.name)).toEqual(["0_游戏素材与调研", "1_资产库", "story", "3_影视改编", "prompts", "edit", "sound", "delivery", "剧目管理"]);
  const library = nav.children![1], people = library.children![0];
  expect(people.name).toBe("人物资产 · 1");
  const selected = new URL(people.navigation_href!, "http://test").search;
  expect(selectedNode(library, "/asset-library", selected)).toBe(false);
  expect(selectedNode(people, "/asset-library", selected)).toBe(true);
  const board = nav.children![3].children![0];
  expect(selectedNode(board, "/drama", "?drama=" + drama)).toBe(true);
  expect(selectedNode(board, "/drama", "?drama=" + drama + "&manage=1")).toBe(false);
});
it("displays thumbnails, audition videos and scene-specific lines on the existing drama route", () => {
  const book = structuredClone(doc);
  const card = book.groups[0].cards[0];
  card.audition = { path: drama + "/test.mp4", label: "人物试镜", seconds: 6, text: "请进" };
  card.lines = [{ scene: "s2", shot: "st1", text: "上楼" }];
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={book} />
  </MemoryRouter>);
  expect(screen.getByLabelText("掌柜试镜").getAttribute("src")).toContain("test.mp4");
  expect(screen.getByText("上楼").closest("a")?.getAttribute("href")).toContain("scene=s2&shot=st1");
  card.audition.path = "https://example.invalid/test.mp4";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});
it("shows two original Seedance takes and rejects assets outside this production", () => {
  const book = structuredClone(doc);
  const card = book.groups[0].cards[0];
  card.audition = { label, path: drama + "/old.mp4", seconds: 7, text: "请进" };
  card.trials = { text: "请进", takes: ["L1", "L2"].map(code => ({
    code, label: "迎客", seconds: 7, path: drama + "/" + code + ".mp4", audio: drama + "/" + code + ".mp3",
  })) };
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={readBook(JSON.stringify(book), drama)} />
  </MemoryRouter>);
  expect(screen.getByLabelText("掌柜试镜 L1").getAttribute("src")).toContain("L1.mp4");
  expect(screen.getByLabelText("L2 原声").getAttribute("src")).toContain("L2.mp3");
  expect(screen.getByLabelText("掌柜试镜").closest("details")?.open).toBe(false);
  card.trials.takes[0].audio = "../escape.mp3";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});
it("keeps previous auditions in a collapsed group without hiding the new pair", () => {
  const book = structuredClone(doc);
  const card = book.groups[0].cards[0];
  card.trials = { text: "请进", takes: ["L3", "L4", "L1", "L2"].map((code, i) => ({
    code, archived: i > 1, label: "迎客", seconds: 7,
    path: drama + "/" + code + ".mp4", audio: drama + "/" + code + ".mp3",
  })) };
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={readBook(JSON.stringify(book), drama)} />
  </MemoryRouter>);
  expect(screen.getByLabelText("Seedance 原声试镜").querySelectorAll("video")).toHaveLength(2);
  expect(screen.getByLabelText("掌柜试镜 L3").closest("details")).toBeNull();
  expect(screen.getByLabelText("L4 原声").closest("details")).toBeNull();
  expect(screen.getByLabelText("掌柜试镜 L1").closest("details")?.open).toBe(false);
  expect(screen.getByText("往期同词试镜 · L1 / L2")).toBeTruthy();
  card.trials.takes[3].path = "../wrong.mp4";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});
it("starts comparison on the selected voice and keeps the separate original film", () => {
  const book = structuredClone(doc);
  const card = book.groups[0].cards[0];
  card.audition = { label, path: drama + "/old.mp4", seconds: 6, text: "请进" };
  const base = { ...sample, code: "H0", duration: 4 };
  card.voiceTest = { line: "请进", reply: "好", baseline: base, chosen: "H5",
    takes: [{ ...base, code: "H1" }, { ...base, code: "H5", path: drama + "/H5.mp3" }] };
  card.lines = [{ text: "请进", scene: "s2", shot: "st8", audio: drama + "/line8.mp3" }];
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={readBook(JSON.stringify(book), drama)} />
  </MemoryRouter>);
  expect(screen.getByLabelText("试音播放器").getAttribute("src")).toContain("H5.mp3");
  expect(screen.getByLabelText("H5 st8").getAttribute("src")).toContain("line8.mp3");
  expect(screen.getByLabelText("掌柜试镜").getAttribute("src")).toContain("old.mp4");
  card.voiceTest.chosen = "unknown";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
  card.voiceTest.chosen = "H1";
  card.lines[0].audio = "https://example.invalid/test.mp3";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});
it("keeps one registered prompts tree and distinguishes shots with the same local number", () => {
  const scenes = ["ep01_s1", "ep02_s1"].map((scene): TreeNode => ({
    type: "directory", name: scene, path: film + "/prompts/scenes/" + scene,
    children: [{
      type: "directory", name: "st1", path: film + "/prompts/scenes/" + scene + "/shots/st1",
      navigation_href: `/drama?episode=ep01&module=prompts&scene=${scene}&shot=${scene}_st1`,
    }],
  }));
  const episode: TreeNode = { type: "directory", name: "ep01", path: film + "/prompts", children: scenes };
  const prompts: TreeNode = { type: "directory", name: "prompts", path: drama + "/prompts", children: [episode] };
  const nav = withContinuity({ ...tree, children: [prompts] }, { [drama]: doc });
  const branch = nav.children!.find(n => n.name === "prompts")!.children!;
  expect(branch).toEqual([episode]);
  const shots = branch[0].children!.map(scene => scene.children![0]);
  const link = new URL(shots[1].navigation_href!, "http://test");
  expect(shots.map(n => selectedNode(n, link.pathname, link.search))).toEqual([false, true]);
  expect(link.searchParams.get("shot")).toBe("ep02_s1_st1");
});
it("keeps the productionKey from the registered timeline when continuity mentions a local number", () => {
  const scene = { type: "directory" as const, path: film + "/prompts/scenes/ep02_s1", name: "ep02_s1",
    navigation_href: "/drama?episode=ep01&module=prompts&scene=ep02_s1" };
  const branch = { type: "directory" as const, name: "prompts", path: drama + "/prompts", children: [scene] };
  const nav = withContinuity({ ...tree, children: [branch] }, { [drama]: doc });
  expect(nav.children!.find(n => n.name === "prompts")!.children).toEqual([scene]);
});
it("blocks references outside the project and ambiguous ids", () => {
  for (const path of ["../escape.mp3", "https://invalid/", "ai_videos/test2/t.mp3"]) {
    expect(() => readBook(JSON.stringify(doc).replace(sample.paired, path), drama)).toThrow();
  }
  expect(() => readBook(JSON.stringify({ ...doc, groups: [...doc.groups, ...doc.groups] }), drama)).toThrow();
});
it("keeps the cast and room navigation together when the registered camera has an underscore", () => {
  const input = structuredClone(doc);
  const hall = { ...input.groups[0].cards[0], id: "shrine_hall", name: "山神庙正殿" };
  input.groups.push({ id: "hillroad", kind: "background", name: "十里坡", cards: [hall] });
  const book = readBook(JSON.stringify(input), drama);
  const library = withContinuity(tree, { [drama]: book }, {}, { [drama]: catalog }).children![1];
  expect(library.children!.map(n => n.name)).toEqual(["人物资产 · 1"]);
  expect(book.groups[1].cards[0].id).toBe("shrine_hall");
  input.groups[1].id = "hill_road";
  hall.id = "正殿_A.1";
  expect(readBook(JSON.stringify(input), drama).groups[1].cards[0].id).toBe(hall.id);
  for (const value of ["", ".", "..", "a/b", "room?x", "room#1", "room\\id", "bad id", null, 1]) {
    expect(() => readBook(JSON.stringify(input).replace(JSON.stringify(hall.id), JSON.stringify(value)), drama)).toThrow();
  }
});
it("switches images, auditions and paired dialogue without changing the main reel", () => {
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={doc} />
  </MemoryRouter>);
  fireEvent.click(screen.getByRole("button", { name: "背面" }));
  expect(screen.getByRole("img", { name: "背面" })).toBeTruthy();
  expect(screen.getByLabelText("A").getAttribute("src")).toContain("take.mp3");
  fireEvent.click(screen.getByRole("button", { name: "对戏" }));
  expect(screen.getByLabelText("A").getAttribute("src")).toContain("pair.mp3");
  expect(screen.getByText("我回来啦")).toBeTruthy();
  expect(screen.getByRole("link", { name: /初遇/ }).getAttribute("href")).toContain("&scene=s2&shot=st1");
});

it("only projects registered subjects and versions, even if source folders or review cards exist", () => {
  const raw = {name:"2_世界观人设", type:"directory" as const, path: drama+"/2_世界观人设"};
  const branch = {...tree, children: [...tree.children!,raw]};
  const docs = structuredClone(doc);
  docs.groups[0].cards.push({...docs.groups[0].cards[0],id:"c3",name:"仅参考"});
  for (const books of [{[drama]:docs}, {}] as Record<string, Continuity>[]) {
    const nav = withContinuity(branch, books, {}, {[drama]:catalog});
    const library = nav.children!.filter(n => n.name === "1_资产库");
    expect(library).toHaveLength(1);
    expect(nav.children).not.toContain(raw);
    expect(library[0].navigation_href).toBe("/asset-library?drama=test");
    const rows = library[0].children![0].children!;
    expect(rows).toHaveLength(1);
    expect(rows[0].navigation_href).toContain("subject=c2");
    expect(rows[0].children![0].navigation_href).toContain("subject=c2&pack=pack2");
    expect(reviewRedirect("/assets", "?drama=" + drama, books)).toBeNull();
    expect(reviewRedirect("/characters", "?drama=" + drama, books)).toBeNull();
  }
});
it("仙剑资产库首项可直接打开制作指南，登记加载前也可访问", () => {
  const path = "ai_videos/xianjian_retake";
  for (const catalogs of [undefined, {[path]:catalog}]) {
    const nav = withContinuity({...tree, path, is_drama:true}, {}, {}, catalogs);
    const guides = nav.children!.find(n => n.name.startsWith("1_资产库"))!.children![0];
    expect(guides.name).toBe("制作指南与模板");
    expect(guides.children!.map(n => n.path)).toEqual([
      path + "/2_世界观人设/环境资产并行制作_场景清单与会话模板.md",
      path + "/2_世界观人设/人物资产并行制作_人物清单与会话模板.md",
    ]);
  }
});

it("pairs a fresh take with the same reply and keeps the baseline and previous auditions", () => {
  const book = structuredClone(doc);
  const take = { ...sample, code: "D1", duration: 4.2 };
  const card = book.groups[0].cards[0];
  card.voiceTest = { line: "请进", reply: "好", baseline: { ...take, code: "D0" }, takes: [take] };
  render(<MemoryRouter initialEntries={[cardHref(drama, "cast", "c2")]}>
    <ProductionCards drama={drama} book={readBook(JSON.stringify(book), drama)} />
  </MemoryRouter>);
  expect(screen.getByRole("button", { name: "原声" })).toBeTruthy();
  fireEvent.click(screen.getByLabelText("接李逍遥的回应"));
  expect(screen.getByLabelText("试音播放器").getAttribute("src")).toContain("pair.mp3");
  expect(screen.getByText("早期试音与对戏")).toBeTruthy();
  card.voiceTest.baseline.path = "external/take.mp3";
  expect(() => readBook(JSON.stringify(book), drama)).toThrow();
});

it("独立测试样本不投影成剧目", () => {
  const children: TreeNode[] = ["xianjian_retake","_internal"].map(name => ({type:"directory", name, path:"ai_videos/"+name}));
  const node: TreeNode = {name:"AI Videos", path:"ai_videos", type:"directory", children};
  expect(withContinuity(node, {}).children?.map(x=>x.name)).toEqual(["xianjian_retake"]);
  expect(node.children).toHaveLength(2);
});

it("keeps a source review selected in the asset library while comparing shots", () => {
  const links = { episode: doc.episode, scenePreviews: [], sceneCuts: [], fidelity: [
    { id: "test", title: "取材对照", digest: "a".repeat(64), path: drama + "/_internal/report.json" },
    { id: "away", title: "其他剧", digest: "b".repeat(64), path: "ai_videos/other/report.json" },
  ] };
  const book = readBook(JSON.stringify(doc), drama, JSON.stringify(links));
  const library = withContinuity(tree, { [drama]:book }, {}, {[drama]:catalog}).children!.find(n=>n.name==="1_资产库")!;
  const rows = library.children!.find(n=>n.name==="原作还原度")!.children!;
  expect(rows.map(n=>n.name)).toEqual(["取材对照"]);
  const search = new URL(rows[0].navigation_href!, "http://test").search;
  expect(selectedNode(rows[0], "/drama", search+"&detail=item&angle=camera")).toBe(true);
  expect(selectedNode(rows[0], "/drama", search.replace("audit=test","audit=other"))).toBe(false);
});
