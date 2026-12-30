import { describe, expect, it } from "vitest";
import { navigationLabel } from "../src/lib/navigationLabel";
import { readdirSync } from "node:fs";
import { resolve } from "node:path";

describe("左侧导航", () => {
  it.each(["ai_videos/xianjian_retake/2_世界观人设/background", "ai_videos/_performances"])("%s 新增分类必须提供中文名", root => {
    const zones = readdirSync(resolve(__dirname, "../../../../../", root), { withFileTypes: true });
    for (const zone of zones.filter(z => z.isDirectory() && !z.name.startsWith("_"))) {
      expect(navigationLabel(zone.name, root + "/" + zone.name), zone.name).toMatch(/\p{Script=Han}/u);
    }
  });

  it.each([
    ["Yuhang", "余杭"], ["wu", "吴地"], ["xianling", "仙灵岛"],
    ["EP01 · xianjian_retake · bg88_st2", "EP01 · 仙剑奇侠传 · bg88_st2"],
    ["buxie_chaofeng", "不屑嘲讽"], ["x01_jingjie_xiuxian.md", "x01_境界_修仙.md"],
    ["long shot · BG12 ST03 · Seedance AI", "long shot · BG12 ST03 · Seedance AI"],
  ])("%s", (input, output) => expect(navigationLabel(input)).toBe(output));

  it("按技能目录区分英文和拼音", () => {
    expect(navigationLabel("long_base", "a/skills/k1005_飞龙探云手/ref/long_base")).toBe("飞龙探云手_base");
  });
});
