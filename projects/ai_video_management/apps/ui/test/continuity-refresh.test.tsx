import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { assetCatalogTarget, useContinuity } from "../src/lib/continuity";
import { ApiError, type TreeNode } from "../src/types";

let notify: (files: string[]) => void;
let continuity = "";
vi.mock("../src/lib/fileEvents", () => ({
  useFileChanges: (_scope: string, cb: typeof notify) => { notify = cb; },
}));
vi.mock("../src/api", () => ({
  fetchFile: async (file: string) => {
    if (file.endsWith("review_navigation.json") || continuity === "missing") throw new ApiError(404, "HTTP 404", null);
    return { content: continuity };
  },
}));

afterEach(() => { continuity = ""; cleanup(); vi.unstubAllGlobals(); });

it("starts only the requested review with its branch, without reloading on expansion or asset changes", async () => {
  continuity = JSON.stringify(doc);
  const requests: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    requests.push(url);
    return Response.json(url.includes("environment-tree") ? catalog : { scenes: [] });
  });
  const stub = { ...branch, branch: true, review_hint: true, children: [] };
  const { result, rerender } = renderHook((node: TreeNode) => useContinuity(node, "", drama), { initialProps: stub as TreeNode });
  await waitFor(() => expect(result.current.ready).toBe(true));
  expect(result.current.books[drama].episode).toBe(doc.episode);
  expect(result.current.navigation?.branch).toBe(true);
  rerender(branch);
  await act(async () => notify([drama + "/2_世界观人设/_internal/render/00412.png",
    drama + "/2_世界观人设/characters/c1/Library/Bee/fullprofile.json"]));
  expect(requests.filter(url => url.includes("environment-tree"))).toHaveLength(1);
  await act(async () => notify([drama + "/_internal/asset_registry.json"]));
  expect(requests.filter(url => url.includes("environment-tree"))).toHaveLength(2);
  expect(requests.filter(url => url.includes("seedance-inputs"))).toHaveLength(1);
});

const drama = "ai_videos/demo";
const original = { type: "directory", path: drama + "/2_世界观人设", name: "2_世界观人设",
  display_name: "1_资产库", navigation_href: "/assets?drama=ai_videos%2Fdemo" } as const;
const branch: TreeNode = { type: "directory", path: drama, name: "demo", is_drama: true,
  children: [{ type: "file", path: drama + "/stages/game_capture", name: "game_capture" }, original] };
const cast = { id: "c1", name: "人物甲", images: [{path: drama + "/portrait.png"}], sources: [], shots: [] };
const room = { ...cast, name: "正殿", id: "shrine_hall" };
const doc = { episode: drama + "/episodes/ep01", preview: drama + "/preview", groups: [
  { kind: "characters", id: "cast", cards: [cast] },
  { kind: "background", id: "hillroad", cards: [room] },
] };

const catalog = {schemaVersion:"drama-assets/v2", drama:"demo", sites:[], tree:null,
  categories: {"角色":[{id:"c1",title:"人物甲",packages:[]}]}};

it("opens the storyboard before the shot index and upgrades navigation for the library", async () => {
  continuity = JSON.stringify(doc);
  let finish!: (response: Response) => void;
  const index = new Promise<Response>(resolve => { finish = resolve; });
  vi.stubGlobal("fetch", async (url: string) => url.includes("seedance-inputs") ? index :
    Response.json({...catalog, navigationOnly: url.includes("navigation=true")}));
  const { result, rerender } = renderHook((full: string) => useContinuity(branch, full), {initialProps: ""});
  await waitFor(() => expect(result.current.ready && result.current.catalogs[drama]?.navigationOnly).toBe(true));
  expect(result.current.books[drama].episode).toBe(doc.episode);
  await act(async () => finish(Response.json({scenes: ["demo/ep01/ep01_s1"]})));
  await waitFor(() => expect(result.current.books[drama].inputScenes).toEqual(["demo/ep01/ep01_s1"]));
  rerender(drama);
  await waitFor(() => expect(result.current.catalogs[drama].navigationOnly).toBe(false));
});
it("keeps one verified catalog when going from an instance to a camera and back", async () => {
  continuity = JSON.stringify(doc);
  const requests: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    if (!url.includes("environment-tree")) return Response.json({ scenes: [] });
    requests.push(url);
    return Response.json({ ...catalog, navigationOnly: url.includes("navigation=true") });
  });
  const instance = "deck=library&kind=background&space=temple&instance=temple";
  const { result, rerender } = renderHook((search: string) => useContinuity(
    branch, assetCatalogTarget("/drama", new URLSearchParams(search), drama),
  ), { initialProps: instance });
  await waitFor(() => expect(result.current.catalogs[drama]?.navigationOnly).toBe(false));
  const original = result.current.catalogs[drama];
  rerender("deck=hillroad&id=shrine_hall&instance=temple");
  rerender(instance + "&camera=shrine_hall");
  expect(result.current.catalogs[drama]).toBe(original);
  expect(requests).toEqual(["/api/environment-tree?drama=demo"]);
});
it("isolates a broken card while preserving the cast and registered space tree, and clears the warning on retry", async () => {
  const tree = { nodes: { world: { title: "世界", parent: null, site: null, area: null } }, passages: [] };
  vi.stubGlobal("fetch", async (url: string) => Response.json(url.includes("environment-tree")
    ? { ...catalog, tree, sites: [{id: "temple", instances: []}] } : { scenes: [] }));
  continuity = JSON.stringify(doc).replace("shrine_hall", "invalid/id");
  const { result } = renderHook(() => useContinuity(branch));
  expect(result.current.navigation?.children?.[1].name).toContain("正在读取");
  await waitFor(() => expect(result.current.ready && result.current.catalogs[drama]).toBeTruthy());
  expect(result.current.issues[drama]).toContain("hillroad/invalid/id");
  const lib = result.current.navigation!.children!.find(node => node.name === "1_资产库")!;
  expect(lib.children!.map(n => n.name)).toEqual(["人物资产 · 1", "场景背景 · 1 空间"]);
  expect(result.current.books[drama].groups[1].cards).toHaveLength(0);
  continuity = JSON.stringify(doc);
  act(() => result.current.retry());
  await waitFor(() => expect(result.current.issues[drama]).toBeUndefined());
  expect(result.current.books[drama].groups[1].cards[0].id).toBe("shrine_hall");
});

it("does not substitute the generic library on parse failures or a missing book with registered sites", async () => {
  vi.stubGlobal("fetch", async () => Response.json(catalog));
  continuity = "{";
  const { result } = renderHook(() => useContinuity(branch));
  await waitFor(() => expect(result.current.issues[drama]).toContain("审看资料读取失败"));
  const first = result.current.navigation!.children![1];
  expect(first.navigation_href).toBe("/asset-library?drama=demo");
  expect(first.children![0].name).toContain("人物资产");
  continuity = "missing";
  act(() => result.current.retry());
  await waitFor(() => expect(result.current.issues[drama]).toContain("continuity.json"));
  expect(result.current.navigation!.children![1]).toEqual(first);
});

it.each([null, [], {...catalog, drama:"other"}, {...catalog, schemaVersion:"drama-assets/v1"}])
("never exposes the raw directory when the registry is missing or invalid (%j)", async body => {
  vi.stubGlobal("fetch", async () => body ? Response.json(body) :
    Response.json({detail:"本剧尚未登记资产"}, {status:404}));
  continuity = "missing";
  const { result } = renderHook(() => useContinuity(branch));
  await waitFor(() => expect(result.current.catalogErrors[drama]).toBeTruthy());
  const library = result.current.navigation!.children![1];
  expect(library.name).toContain(body ? "读取失败" : "未登记");
  expect(library.navigation_href).toBe("/asset-library?drama=demo");
  expect(library.children).toBeUndefined();
  expect(JSON.stringify(result.current.navigation)).not.toContain("/assets?");
});

it("loads the registry for a drama without game capture and never requests a folder inventory", async () => {
  const fetcher = vi.fn(async () => Response.json(catalog));
  vi.stubGlobal("fetch", fetcher);
  const {result} = renderHook(() => useContinuity({...branch, children:[original]}));
  await waitFor(() => expect(result.current.catalogs[drama]).toEqual(catalog));
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(fetcher).toHaveBeenCalledWith("/api/environment-tree?drama=demo&navigation=true", expect.anything());
  expect(result.current.navigation!.children![0].children![0].name).toContain("人物资产");
});

it("finishes the first library load and coalesces changes while a spatial request is pending", async () => {
  const path = "ai_videos/example";
  const tree = { path, is_drama: true, children: [{ name: "game_capture" }] } as TreeNode;
  const replies: Array<(res: Response) => void> = [];
  vi.stubGlobal("fetch", (url: string) => url.includes("environment-tree")
    ? new Promise<Response>(resolve => replies.push(resolve))
    : Promise.resolve(Response.json({ scenes: [] })));
  const { result } = renderHook(() => useContinuity(tree));
  expect(result.current.ready).toBe(false);
  for (let i = 0; i < 5; i++) act(() => notify([path + "/_internal/asset_registry.json"]));
  expect(replies).toHaveLength(1);
  await act(async () => replies[0](Response.json({...catalog, drama:"example"})));
  await waitFor(() => expect(result.current.catalogs[path]).toBeTruthy());
  expect(replies).toHaveLength(2);
  await act(async () => replies[1](Response.json({...catalog, drama:"example"})));
  expect(replies).toHaveLength(2);
});
