import { expect, it } from "vitest";
import { assetPageDrama, selectedNode, spaceTree, type SpatialTree } from "../src/lib/continuity";

const drama = "ai_videos/xianjian_retake";
const space = { kind: "地区", placement: null, collections: {}, states: {}, site: null, area: null };
const tree: SpatialTree = { passages: [], nodes: {
  world: { ...space, title: "仙剑世界", parent: null },
  isles: { ...space, title: "仙灵岛", parent: "world" },
  island: { ...space, title: "岛岸", parent: "isles", site: "island" },
} };

function pages(owner: string) {
  return spaceTree(owner, owner + "/stages/continuity/library/background", tree, []).children![0].children![0].children!;
}

it("在仙剑的仙灵岛资产目录中常驻勘景、交接和进度，保留原场景和原地址", () => {
  const nodes = pages(drama);
  expect(nodes.map(node => node.name)).toEqual(["勘景对照", "资产验收与交接", "分项进度", "岛岸"]);
  expect(pages("ai_videos/example").map(node => node.name)).toEqual(["岛岸"]);
  const entries = nodes.slice(0, 3);
  const urls = entries.map(node => node.navigation_href ?? "/file/" + encodeURIComponent(node.path));
  expect(urls.map(url => decodeURIComponent(url))).toEqual([
    "/xianjian-island-98/index.html",
    "/file/ai_videos/xianjian_retake/2_世界观人设/仙灵岛及水月宫_资产验收与交接.md",
    "/file/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/进度.md",
  ]);
  for (const [i, url] of urls.entries()) {
    expect(assetPageDrama(url)).toBe(drama);
    expect(entries[i].lifetime).toBe("persistent");
    expect(entries.filter(node => selectedNode(node, url, "") ||
      (!node.navigation_href && "/file/" + encodeURIComponent(node.path) === url))).toEqual([entries[i]]);
  }
  expect(assetPageDrama("/file/%")).toBe("");
  expect(assetPageDrama("/file/other.md")).toBe("");
  expect(assetPageDrama("/else/index.html")).toBe("");
});
