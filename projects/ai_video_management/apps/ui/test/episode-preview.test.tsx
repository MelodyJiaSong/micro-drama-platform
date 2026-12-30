import { expect, it } from "vitest";
import {
  episodePreviewHref, joinedShots, latestSceneCut, parseDialogue, parseEpisodePath, pickTake, shotAt, shotStart, takesFromTree, verdictFromStatus,
} from "../src/lib/episodePreview";
import type { CutVersion, EpisodeCuts, EpisodeJoin } from "../src/lib/sceneCuts";
import type { TreeNode } from "../src/types";

const ep = "ai_videos/demo/episodes/ep01";

it("keeps reordered and repeated shot events and clips the outgoing dissolve interval", () => {
  const join = { segments: [{ scene: "s1", start: 0, duration: 9 }, { scene: "s2", start: 8.5, duration: 2 }] } as EpisodeJoin;
  const cuts = {
    s1: { events: [{ shot: "st3", start: 0, duration: 3 }, { shot: "st1", start: 3, duration: 3 }, { shot: "st3", start: 6, duration: 3 }] } as CutVersion,
    s2: { events: [{ shot: "st1", start: 0, duration: 2 }] } as CutVersion,
  };
  expect(joinedShots(join, cuts).map(s => [s.key, s.start, s.end])).toEqual([
    ["s1_st3", 0, 3], ["s1_st1", 3, 6], ["s1_st3", 6, 8.5], ["s2_st1", 8.5, 10.5],
  ]);
});

it("uses the scene version rendered into the episode even when a newer cut exists", () => {
  const oldCut = { version: 2, video: "v2.mp4", events: [{ shot: "st1", start: 0 }, { shot: "st2", start: 5 }] } as CutVersion;
  const newCut = { version: 3, video: "v3.mp4", events: [{ shot: "st1", start: 0 }, { shot: "st2", start: 2 }] } as CutVersion;
  const cuts = { scenes: [{ scene: "s3", final: [oldCut, newCut] }] } as EpisodeCuts;
  const join = { segments: [{ scene: "s3", cut_version: 2, start: 10, duration: 10 }] } as EpisodeJoin;
  const selected = { s3: latestSceneCut(cuts, "s3", join.segments[0].cut_version) };
  expect(selected.s3).toBe(oldCut);
  expect(shotAt(13, join, selected)?.key).toBe("s3_st1");
  expect(shotStart("s3_st2", join, selected)).toBe(15);
  expect(latestSceneCut(cuts, "s3", 99)).toBeNull();
});

it("only accepts an episode folder (follow-up 326)", () => {
  expect(parseEpisodePath(`${ep}/`)).toEqual({ dramaPath: "ai_videos/demo", episode: "ep01" });
  expect(parseEpisodePath(`${ep}/scenes/s1`)).toBeNull();
  expect(episodePreviewHref(ep)).toBe(`/episode-preview?path=${encodeURIComponent(ep)}`);
});

it("opens named audition and pilot previews with their original episode identity", () => {
  const topic = "ai_videos/edu_videos/tansuo/t11_inside_an_artery";
  expect(parseEpisodePath(`${topic}/previews/music174`)).toEqual({ dramaPath: "ai_videos/edu_videos/tansuo", episode: "t11_inside_an_artery" });
  expect(parseEpisodePath(`${topic}/previews/pilot_zh/`)).toEqual(parseEpisodePath(topic));
  expect(parseEpisodePath(`${ep}/previews/rough-v2`)).toEqual(parseEpisodePath(ep));
  const dated = "ai_videos/edu_videos/redian_xiangying/2026-11-28/03_production/t04_car_ai_boundaries";
  expect(parseEpisodePath(`${dated}/previews/native_zh`)).toEqual(parseEpisodePath(dated));
  for (const invalid of ["previews", "previews/../music174", "previews/music174/extra", "scenes/s1/previews/music174", "previews/a/previews/b"]) {
    expect(parseEpisodePath(`${topic}/${invalid}`)).toBeNull();
  }
});

it("opens dated hotspot production previews while rejecting research and invalid dates", () => {
  const base = "ai_videos/edu_videos/redian_xiangying/2026-11-28";
  expect(parseEpisodePath(`${base}/03_production/t04_car_ai_boundaries/`)).toEqual({
    dramaPath: "ai_videos/edu_videos/redian_xiangying", episode: "t04_car_ai_boundaries",
  });
  expect(parseEpisodePath(`${base}/02_topic/t04_car_ai_boundaries`)).toBeNull();
  expect(parseEpisodePath(`${base}/03_production/t04_car_ai_boundaries/scenes/s1`)).toBeNull();
  expect(parseEpisodePath("ai_videos/edu_videos/redian_xiangying/2026-02-30/03_production/t04_car_ai_boundaries")).toBeNull();
});

it("splits dialogue by speaker, marks Latin lines and attaches glosses", () => {
  const lines = parseDialogue("Felix（拉丁语，洪亮带笑）：Salve! / Riley（学着说，美式英语）：Salve! / Riley：Okay.", { "Salve!": "你好！" });
  expect(lines.map(l => [l.who, l.foreign, l.gloss])).toEqual([["Felix", true, "你好！"], ["Riley", false, "你好！"], ["Riley", false, ""]]);
  expect(parseDialogue("")).toEqual([]);
});

it("reads the verdict off review.md's 状态 line", () => {
  expect(verdictFromStatus("已审核（保留）")).toBe("ok");
  expect(verdictFromStatus("已审核（保留，有备注）")).toBe("note");
  expect(verdictFromStatus("已审核（重出）")).toBe("redo");
  expect(verdictFromStatus("")).toBe("pending");
});

it("prefers the take the scene cut uses, else the newest take with a video", () => {
  const r = `${ep}/scenes/s1/shots/st3/renders`;
  const take = (name: string, files: string[]): TreeNode => ({ type: "directory", name, path: `${r}/${name}`,
    children: files.map(f => ({ type: f.endsWith(".mp4") ? "video" : "file", name: f, path: `${r}/${name}/${f}` }) as TreeNode) });
  const tree: TreeNode = { type: "directory", name: "renders", path: r, children: [
    take("20261106-231858_477425d8", ["a.mp4", "review.md"]), take("20261107-011606_2e74fd12", ["b.mp4", "review.md"]),
    take("20261107-020000_pending00", ["generation.json"]), { type: "directory", name: ".pending", path: `${r}/.pending`, children: [] }] };
  const takes = takesFromTree(tree);
  expect(takes.map(t => t.name)).toEqual(["20261107-011606_2e74fd12", "20261106-231858_477425d8"]);
  expect(pickTake(takes, null)?.video).toBe(`${r}/20261107-011606_2e74fd12/b.mp4`);
  expect(pickTake(takes, "20261106-231858_477425d8")?.review).toBe(`${r}/20261106-231858_477425d8/review.md`);
});

it("maps episode time to scene and shot through the scene cuts, dissolve overlap included", () => {
  const ev = (shot: string, start: number, duration: number) => ({ shot, start, duration }) as CutVersion["events"][number];
  const cuts = { s1: { events: [ev("st1", 0, 6), ev("st2", 6, 12)] }, s2: { events: [ev("st1", 0, 5)] } } as unknown as Record<string, CutVersion>;
  const join = { segments: [{ scene: "s1", cut_version: 1, start: 0, duration: 18 }, { scene: "s2", cut_version: 1, start: 17.25, duration: 5 }] } as EpisodeJoin;
  expect(shotAt(3, join, cuts)?.key).toBe("s1_st1");
  expect(shotAt(10, join, cuts)?.key).toBe("s1_st2");
  expect(shotAt(17.5, join, cuts)?.key).toBe("s2_st1");
  expect(shotStart("s1_st2", join, cuts)).toBe(6);
  expect(shotStart("s2_st1", join, cuts)).toBe(17.25);
  expect(shotAt(3, null, cuts)).toBeNull();
});

it("keeps the part in the scene key when finding the shot start", () => {
  const id = "part_with_underscores_s1";
  const join = { segments: [{ scene: id, start: 3 }] } as unknown as Parameters<typeof shotStart>[1];
  const cuts = { [id]: { events: [{ shot: "st1", start: 2 }] } } as unknown as Parameters<typeof shotStart>[2];
  expect(shotStart(id + "_st1", join, cuts)).toBe(5);
});

it("accepts suffixed episode folders and finds the film segment at a time (follow-up 328)", async () => {
  const { episodeNumber, filmIndexAt } = await import("../src/lib/episodePreview");
  const sfx = "ai_videos/zhenshi_chidu/episodes/ep01_largest_land_animals";
  expect(parseEpisodePath(sfx)).toEqual({ dramaPath: "ai_videos/zhenshi_chidu", episode: "ep01_largest_land_animals" });
  expect(parseEpisodePath("ai_videos/edu_videos/ai_terms/t01_overfitting")).toEqual({ dramaPath: "ai_videos/edu_videos/ai_terms", episode: "t01_overfitting" });
  expect(parseEpisodePath("ai_videos/edu_videos/ai_terms/_shared")).toBeNull();
  const { previewFile } = await import("../src/lib/episodePreview");
  expect(previewFile("ai_videos/edu_videos/ai_terms/t01_overfitting")).toBe("ai_videos/edu_videos/ai_terms/t01_overfitting/preview.json");
  expect(previewFile("ai_videos/edu_videos/ai_terms/t01_overfitting", "zh")).toBe("ai_videos/edu_videos/ai_terms/t01_overfitting/preview.json");
  expect(previewFile("ai_videos/edu_videos/ai_terms/t01_overfitting", "en")).toBe("ai_videos/edu_videos/ai_terms/t01_overfitting/preview.en.json");
  expect(previewFile("ai_videos/edu_videos/ai_terms/t01_overfitting", "../x")).toBe("ai_videos/edu_videos/ai_terms/t01_overfitting/preview.json");
  expect(episodeNumber("ep01_largest_land_animals")).toBe(1);
  expect(episodeNumber("ep12")).toBe(12);
  const items = [{ t: 0, end: 7, title: "hook" }, { t: 7, end: 14.5, title: "#30" }, { t: 14.5, end: 21, title: "#28" }];
  expect(filmIndexAt(0, items)).toBe(0);
  expect(filmIndexAt(7.2, items)).toBe(1);
  expect(filmIndexAt(30, items)).toBe(2);
  expect(filmIndexAt(-1, items)).toBe(-1);
});
