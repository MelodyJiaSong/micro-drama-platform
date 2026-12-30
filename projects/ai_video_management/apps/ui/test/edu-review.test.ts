import { expect, it } from "vitest";
import { eduReviewHref, isReviewPath, parseEduReview, statusTone } from "../src/lib/eduReview";

const dir = "ai_videos/edu_videos/_shared/design";

it("links to teaching samples by directory", () => {
  expect(eduReviewHref(dir)).toBe(`/edu-review?path=${encodeURIComponent(dir)}`);
});

it("normalises review.json: kinds from extensions, drops broken items, flags duplicate ids", () => {
  const { review, problems } = parseEduReview({
    title: "课程设计", character: "样张",
    sections: [
      { id: "V", title: "动画", layout: "wide", items: [{ id: "V1", label: "中英", path: `${dir}/demo.mp4` }] },
      { id: "E", title: "样张", items: [
        { id: "E01", label: "开心", path: `${dir}/expressions/a.png`, status: "要修" },
        { id: "E01", label: "重复", path: `${dir}/expressions/b.png` },
        { label: "缺编号", path: `${dir}/x.png` },
        { id: "A1", path: `${dir}/views/sample.mp3` },
      ] },
    ],
  });
  expect(review?.sections.map(s => [s.id, s.layout, s.items.map(i => `${i.id}:${i.kind}`)])).toEqual([
    ["V", "wide", ["V1:video"]],
    ["E", "grid", ["E01:image", "E01:image", "A1:audio"]],
  ]);
  expect(review?.sections[1].items[2].label).toBe("A1");
  expect(problems).toEqual(["编号 E01 重复", "「样张」里有一项缺编号或路径"]);
});

it("rejects a file without sections and grades statuses", () => {
  expect(parseEduReview(null).review).toBeNull();
  expect(parseEduReview({ sections: [] }).problems).toEqual(["review.json 没有任何分区"]);
  expect(statusTone("通过（用户）")).toBe("ok");
  expect(statusTone("要修：嘴太大")).toBe("fix");
  expect(statusTone("待审")).toBe("pending");
  expect(statusTone()).toBe("pending");
});

it("restricts the sample viewer to the teaching directory", () => {
  expect(isReviewPath(dir)).toBe(true);
  expect(isReviewPath("ai_videos/edu_videos/_shared/voice_lab")).toBe(true);
  expect(isReviewPath("specs/edu_video")).toBe(false);
  expect(isReviewPath("ai_videos")).toBe(false);
  expect(isReviewPath("ai_videos/demo/2_世界观人设/characters/c1")).toBe(false);
  expect(isReviewPath("ai_videos/edu_videos/../demo")).toBe(false);
  expect(isReviewPath("ai_videos/edu_videos/..\\demo")).toBe(false);
  const parsed = parseEduReview({ sections: [{ items: [{ id: "X", path: "ai_videos/demo/c1.png" }] }] });
  expect(parsed.review?.sections[0].items).toHaveLength(0);
  expect(parsed.problems).toEqual(["X 的路径不在教学目录"]);
});
