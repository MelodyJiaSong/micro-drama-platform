import {expect, it} from "vitest";
import {innSurveyPair, innWellCaption} from "../src/lib/innSurvey";

it("院落方位由当前实例的井心与门石计算，旧工程和缺测页不继承新版方向", () => {
  const caption = (x: number) => innWellCaption({门石: ["门石", 3.4, -12.879, 0], 井心: ["水面", x, -20.731, .202]});
  expect(caption(7.52)).toMatch(/右手.*以东 4.12 米/);
  expect(caption(-.72)).toMatch(/左手.*以西 4.12 米/);
  expect(caption(3.4)).toContain("对齐");
  expect(innWellCaption({})).not.toMatch(/右手|左手|NaN/);
});

it.each([["正向","正向"],["反向","反向"],["侧向","侧向"],["广角空间总览","广角"],["俯视布局","俯视剖切"]])
("定装与同一机位的勘景图可以往返切换 %s", (photo, angle) => {
  const survey = "同版工程 · "+angle;
  const files = {[photo]:{fileState:"ready"}, [survey]:{fileState:"ready"}};
  expect(innSurveyPair(photo,files)?.key).toBe(survey);
  expect(innSurveyPair(survey,files)?.key).toBe(photo);
  expect(innSurveyPair(photo,{...files,[survey]:{fileState:"invalid"}})).toBeUndefined();
  expect(innSurveyPair("同版工程 · 侧向对照 · 井西向东",files)).toBeUndefined();
});
