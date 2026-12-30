import { expect, it } from "vitest";
import { assetPageDrama, spaceTree, type SpatialTree } from "../src/lib/continuity";

const drama = "ai_videos/xianjian_retake";
const base = { kind: "地区", placement: null, collections: {}, states: {}, site: null, area: null };
const tree: SpatialTree = { passages: [], nodes: {
  world: { ...base, title: "仙剑世界", parent: null },
  slope: { ...base, title: "十里坡", parent: "world" },
  hill: { ...base, title: "十里坡山径", parent: "slope", site: "hill" },
  temple: { ...base, title: "十里坡山神庙", parent: "slope", site: "temple" },
} };
const sites = ["hill", "temple"].map(id => ({
  id, title: tree.nodes[id].title, instances: [{ id, title: "基准", areas: [] }],
}));

it("十里坡组的常驻验收页在两个地点旁只列一次，刷新能定位到本剧", () => {
  const entries = (owner: string, list = sites) =>
    spaceTree(owner, owner + "/stages/continuity/library/background", tree, list)
      .children![0].children![0].children!;
  const rows = entries(drama);
  expect(rows.map(n => n.name)).toEqual(["十里坡山径", "十里坡山神庙", "十里坡及山神庙 · 验收与交接"]);
  for (const [index, site] of sites.entries()) {
    expect(rows[index].children).toHaveLength(1);
    expect(rows[index].children![0].navigation_href).toContain("space=" + site.id + "&instance=" + site.id);
  }
  const file = drama + "/2_世界观人设/background/十里坡及山神庙_分项验收.md";
  expect(rows[2]).toMatchObject({ type: "file", lifetime: "persistent", path: file });
  expect(assetPageDrama("/file/" + encodeURIComponent(file))).toBe(drama);
  expect(entries("ai_videos/demo")).toHaveLength(2);
  expect(entries(drama, sites.slice(0, 1))).toHaveLength(2);
  expect(assetPageDrama("/file/" + encodeURIComponent(file + ".old"))).toBe("");
});
