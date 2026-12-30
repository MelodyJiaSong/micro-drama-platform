import { describe, expect, it } from "vitest";
import { isCharacterVideoPath } from "../src/components/SiblingMedia";
import { collectDramaNodes } from "../src/lib/dramas";
import type { TreeNode } from "../src/types";

const CH = "ai_videos/demo/2_世界观人设/characters";
describe("character source files", () => {
  it("collects just drama identities regardless of nested character source files", () => {
    const demo: TreeNode = {type:"directory", path:"ai_videos/demo", name:"demo", is_drama:true, children:[
      {type:"directory",path:CH, name:"characters", children:[{type:"directory", path:CH+"/c1_Aaron", name:"c1_Aaron"}]},
    ]};
    expect(collectDramaNodes(demo)).toEqual([demo]);
  });

  it("gates the view-extraction button on flat and grouped turntables only", () => {
    expect(isCharacterVideoPath(`${CH}/c1_Aaron/c1_Aaron_turntable.mp4`)).toBe(true);
    expect(isCharacterVideoPath(`${CH}/近卫_sentinel/c65_Axe/c65_Axe_turntable.mp4`)).toBe(true);
    expect(isCharacterVideoPath(`${CH}/c1_Aaron/c1-1_铠甲/clip.mp4`)).toBe(false);
    expect(isCharacterVideoPath(`${CH}/近卫_sentinel/clip.mp4`)).toBe(false);
    expect(isCharacterVideoPath(`${CH}/c1_Aaron/video.mp4`)).toBe(false);
    expect(isCharacterVideoPath("ai_videos/demo/characters/c1_x/a.mp4")).toBe(false);
    expect(isCharacterVideoPath("ai_videos/demo/old/characters/c1_x/a.mp4")).toBe(false);
    expect(isCharacterVideoPath("ai_videos/demo/_series/characters/c1_x/a.mp4")).toBe(true);
    expect(isCharacterVideoPath("ai_videos/demo/member/2_世界观人设/characters/c1_x/a.mp4")).toBe(true);
  });
});
