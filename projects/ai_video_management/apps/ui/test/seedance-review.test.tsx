import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { EpisodeFilmPreview } from "../src/components/EpisodeFilmPreview";
import { generationPrompt, type PreviewNotes, type SeedancePlan } from "../src/lib/episodePreview";

afterEach(cleanup);

const plan: SeedancePlan = {
  cutSha256: "abcd", model: "Seedance", format: "16:9",
  groups: [1, 2].map(i => ({
    id: "G" + i, title: "段落" + i, seconds: 5,
    prefix: "组内要求", suffix: "共同限制", shots: [{ item: i, text: "本镜内容" + i }],
    promptPath: "group" + i + "/prompt.txt", promptSha256: "1234",
    inputs: [{ kind: "image", name: "布景" + i, path: "ref" + i + ".jpg", tag: "@图片1",
      bytes: 23, sha256: "ff", role: "方向" }],
  })),
};
function mount(seedance?: SeedancePlan, query = "", pairedPreview?: PreviewNotes["pairedPreview"]) {
  const notes: PreviewNotes = {
    video: "cut.mp4", sha256: "abcd", duration: 10, seedance, pairedPreview,
    chapters: [{ id: "s17", title: "街道", t: 0 }],
    items: [1, 2].map(i => ({ title: "镜头" + i, chapter: "s17", shot: "st" + i, t: 5 * i - 5, end: 5 * i })),
  };
  const path = "ai_videos/demo/episodes/ep03/previews/take";
  return render(<MemoryRouter initialEntries={["/episode-preview?path=" + path + query]}>
    <EpisodeFilmPreview path={path} dramaPath="ai_videos/demo" episode="ep03" notes={notes} revision={1} />
  </MemoryRouter>);
}

it("keeps the master in place and follows its clock through a group boundary", () => {
  const { container } = mount(plan);
  const media = container.querySelector("video")!;
  media.currentTime = 3.1;
  media.playbackRate = 1.5;
  fireEvent.timeUpdate(media);
  fireEvent.click(screen.getByText("Seedance 镜头与参考"));
  expect(screen.getByRole("button", { name: "@图片1 布景1" })).toBeVisible();
  expect(screen.getByText("S17 · st1", { exact: false, selector: ".ep-now-id" })).toBeVisible();
  expect(media.currentTime).toBe(3.1);
  media.currentTime = 5;
  fireEvent.timeUpdate(media);
  expect(container.querySelector(".sd-line")).toHaveTextContent("本镜内容2");
  expect(screen.getByRole("button", { name: "@图片1 布景2" })).toBeVisible();
  expect(screen.queryByRole("button", { name: "@图片1 布景1" })).toBeNull();
  expect(generationPrompt(plan.groups[1])).toBe("组内要求\n本镜内容2\n共同限制");
  fireEvent.click(screen.getByText("完整预览"));
  expect(container.querySelector("video")).toBe(media);
  expect(media.currentTime).toBe(5);
  expect(media.playbackRate).toBe(1.5);
  expect(media.paused).toBe(true);
});

it("lists every shot with its full prompt and ordered model inputs, excluding local plates", () => {
  const ref = plan.groups[0].inputs[0];
  const { container } = mount({ ...plan, groups: [{ ...plan.groups[0],
    space: { localReferences: [{ ...ref, name: "校准机位", path: "local.png" }] },
    inputs: [ref, { ...ref, kind: "video", name: "走位", path: "walk.mp4", tag: "@视频1" },
      { ...ref, kind: "audio", name: "对白", path: "line.wav", tag: "@音频1" }] }, plan.groups[1]] },
    "&view=inputs&scene=s17");
  const cards = container.querySelectorAll(".sd-shot");
  expect(cards).toHaveLength(2);
  expect(cards[0].querySelector("details")).toHaveAttribute("open");
  expect(cards[0].querySelector(".sd-text")).toHaveTextContent("组内要求本镜内容1共同限制");
  expect(Array.from(cards[0].querySelectorAll("article b"), el => el.textContent))
    .toEqual(["@图片1 · 布景1", "@视频1 · 走位", "@音频1 · 对白"]);
  expect(cards[0]).not.toHaveTextContent("校准机位");
  expect(cards[1]).toHaveTextContent("本镜内容2");
});

it("refuses to show an earlier cut's package on a direct link", () => {
  mount({ ...plan, cutSha256: "old" }, "&view=seedance");
  expect(screen.getByRole("alert")).toHaveTextContent("版本不一致");
  expect(screen.queryByText("下载 TXT")).toBeNull();
});

it("distinguishes missing files from an explicit text-only plan", () => {
  const group = { ...plan.groups[0], inputs: [] };
  mount({ ...plan, groups: [group] }, "&view=seedance");
  expect(screen.getByRole("alert")).toHaveTextContent("缺少生成资料");
  cleanup();
  mount({ ...plan, groups: [{ ...group, textOnly: true }] }, "&view=seedance");
  expect(screen.getByText(/纯文本生成/)).toBeVisible();
});

it("does not invent an upload package on legacy previews", () => {
  mount();
  expect(screen.queryByText("Seedance 镜头与参考")).toBeNull();
});

it("keeps old references inspectable without promising to upload them", () => {
  mount(plan, "&view=seedance");
  expect(screen.getByText(/原清单未分用途/)).toBeVisible();
  expect(screen.getByRole("button", { name: "@图片1 布景1" })).toBeVisible();
  expect(screen.queryByText(/生成参考/)).toBeNull();
});

it("shows local calibration separately and flags a conflicting declaration", () => {
  const group = plan.groups[0];
  const local = { ...group.inputs[0], name: "同机位简模", tag: "本地空景", path: "cam.png", sha256: "aa" };
  const marked: SeedancePlan = {
    ...plan,
    groups: [{ ...group, space: { localReferences: [local] } }],
    visualUsage: {
      "cam.png": { kind: "image", sha256: "aa", referenceUse: "preview-only", purpose: "calibration" },
      "ref1.jpg": { kind: "image", sha256: "ff", referenceUse: "generation-reference", purpose: "plate" },
    },
  };
  mount(marked, "&view=seedance");
  expect(screen.getByText("生成参考 · 1")).toBeVisible();
  expect(screen.getByText("方向")).toBeVisible();
  expect(screen.getByText("仅预览 · 不上传 · 1")).toBeVisible();
  expect(screen.getByRole("button", { name: "本地空景 同机位简模" })).toBeVisible();
  expect(screen.queryByRole("alert")).toBeNull();
  cleanup();
  marked.visualUsage!["ref1.jpg"].referenceUse = "preview-only";
  mount(marked, "&view=seedance");
  expect(screen.getByRole("alert")).toHaveTextContent("不能直接出片");
  expect(screen.queryByText("生成参考 · 1")).toBeNull();
  cleanup();
  marked.visualUsage!["ref1.jpg"].referenceUse = "generation-reference";
  marked.visualUsage!["elsewhere.mp4"] = { kind: "video", sha256: "ff", referenceUse: "preview-only", purpose: "blocking" };
  mount(marked, "&view=seedance");
  expect(screen.getByRole("alert")).toHaveTextContent("不能直接出片");
});

it("switches two layers of the same decoded frame while preserving the soundtrack and current shot", () => {
  const { container } = mount(plan, "", { path: "pair.mp4", sha256: "abcdef", cutSha256: "abcd" });
  const media = container.querySelector("video")!;
  media.currentTime = 5.9;
  media.playbackRate = 0.5;
  fireEvent.timeUpdate(media);
  expect(media.src).toContain("pair.mp4");
  fireEvent.click(screen.getByText("几何走位"));
  expect(media).toHaveAttribute("data-layer", "geometry");
  fireEvent.click(screen.getByText("Seedance 镜头与参考"));
  expect(container.querySelector(".sd-line")).toHaveTextContent("本镜内容2");
  fireEvent.click(screen.getByText("电影预演"));
  expect(container.querySelector("video")).toBe(media);
  expect(media).toHaveAttribute("data-layer", "review");
  expect(media.currentTime).toBe(5.9);
  expect(media.playbackRate).toBe(0.5);
  expect(media.src).toContain("pair.mp4");
});

it("does not display an outdated or broken dual-layer render", () => {
  const pair = { path: "pair.mp4", sha256: "abcdef", cutSha256: "old" };
  mount(plan, "&view=geometry", pair);
  expect(screen.queryByText("几何走位")).toBeNull();
  cleanup();
  const { container } = mount(plan, "&view=geometry", { ...pair, cutSha256: "abcd" });
  const media = container.querySelector("video")!;
  expect(media).toHaveAttribute("data-layer", "geometry");
  fireEvent.error(media);
  expect(screen.queryByText("几何走位")).toBeNull();
  expect(media.src).toContain("cut.mp4");
});

it("freezes the shared player on the selected geometry frame, within the current shot only", () => {
  const study = { ...plan, groups: plan.groups.map((group, i) => ({
    ...group, shots: [{ ...group.shots[0], referenceTime: i ? 6.275 : 8 }],
  })) };
  const { container } = mount(study, "", { path: "pair.mp4", sha256: "abcdef", cutSha256: "abcd" });
  const media = container.querySelector("video")!;
  expect(screen.queryByText("定格本镜参考帧")).toBeNull();
  media.pause = vi.fn();
  media.currentTime = 7;
  fireEvent.timeUpdate(media);
  fireEvent.click(screen.getByText("定格本镜参考帧"));
  fireEvent.click(screen.getByText("几何走位"));
  expect(media.pause).toHaveBeenCalledOnce();
  expect(media.currentTime).toBe(6.275);
  expect(media.paused).toBe(true);
});
