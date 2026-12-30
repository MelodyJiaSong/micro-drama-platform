import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { fetchFile } from "../src/api";
import { ApiError } from "../src/types";
import { EpisodePreviewPage } from "../src/components/EpisodePreviewPage";
import { StoryboardPreviewPage } from "../src/components/StoryboardPreviewPage";
import { StoryboardFeedback } from "../src/components/StoryboardFeedback";
import { StoryboardPlayer } from "../src/components/StoryboardPlayer";
import { audioPreviewHref, previewFile, stillAt } from "../src/lib/episodePreview";

vi.mock("../src/api", async importOriginal => ({ ...await importOriginal<typeof import("../src/api")>(), fetchFile: vi.fn() }));
afterEach(() => { cleanup(); vi.clearAllMocks(); vi.restoreAllMocks(); });

const TOPIC = "ai_videos/edu_videos/tansuo/t01_inside_a_chip";

it.each([false, true])("shows internal episode navigation in a shared folder (source reel: %s)", async source => {
  const path = "ai_videos/test/episodes/ep01/previews/third";
  const href = "/episode-preview?path=ai_videos/test/episodes/ep01/previews/fourth";
  vi.mocked(fetchFile).mockImplementation(async name => {
    if (!name.endsWith("preview.json")) throw Error("missing");
    return file({
      part: "ep03", video: "clip.mp4", title: "报急", duration: 4,
      items: [{ title: "S22 · st1", t: 0, end: 4 }],
      navigation: [{ label: "下一集", href }, { label: "站外", href: "https://example.org" }],
    });
  });
  const books = source ? { "ai_videos/test": {
    episode: "ai_videos/test/episodes/ep01", title: "试片", preview: path, groups: [],
    sourceReels: [{ id: "g1", title: "实机", path }],
  } } : undefined;
  render(<MemoryRouter initialEntries={["/episode-preview?path=" + path]}><EpisodePreviewPage books={books} /></MemoryRouter>);
  await screen.findByRole("heading", { name: "报急" });
  expect(screen.getByText(source ? /游戏素材 · 实机连看与复战/ : /单集预览 · EP3/)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "下一集" })).toHaveAttribute("href", href);
  expect(screen.queryByText("站外")).toBeNull();
});

it("picks the current still at a cut and on backward seeks without changing shot numbers", () => {
  const item = { title: "st2", t: 3, end: 6, image: "base.png",
    frames: [{ t: 3.01, image: "enter.webp" }, { t: 4.42, image: "hand.webp" }, { t: 5.1, image: "exit.webp" }] };
  expect([3, 3.1, 4.42, 5.9, 3.1].map(t => stillAt(item, t))).toEqual(
    ["base.png", "enter.webp", "hand.webp", "exit.webp", "enter.webp"]);
  expect(stillAt(undefined, 0)).toBeUndefined();
});

it("shows a voiced trial with two mixes, an insert, optional captions, shot link and source", async () => {
  const path = "ai_videos/test/episodes/ep01/previews/room";
  vi.mocked(fetchFile).mockResolvedValue(file({
    kind: "storyboard", title: "早晨", duration: 6, audio: "one.m4a",
    downloads: [{ label: "试片资料", file: "G001-review.zip" }, { label: "越界", file: "../other.zip" },
      { label: "不能下载", file: "anything.html" }],
    audioTracks: [{ label: "器乐", path: "one.m4a" }, { label: "实录", path: "two.m4a" }],
    chapters: [{ id: "s1", title: "卧房", t: 0 }],
    items: [{ title: "st1 · 枕边", chapter: "s1", t: 0, end: 3, image: "a.png" },
      { title: "st2 · 回头", chapter: "s1", t: 3, end: 6, image: "b.png", frames: [{ t: 4.5, image: "hand.png" }], source: "/game-capture?scene=G001" }],
    cues: [{ t: 4.3, end: 5.8, text: "回头看" }],
  }));
  const { container } = render(<MemoryRouter initialEntries={["/episode-preview?path=" + path + "&audio=1&scene=s1&shot=st2"]}>
    <EpisodePreviewPage /></MemoryRouter>);
  await screen.findByRole("heading", { name: "早晨" });
  const audio = container.querySelector("audio")!;
  fireEvent.loadedMetadata(audio);
  expect(audio.currentTime).toBeCloseTo(3.05);
  audio.currentTime = 4.9;
  fireEvent.timeUpdate(audio);
  expect(container.querySelector(".sr-picture img")?.getAttribute("src")).toContain("hand.png");
  expect(screen.getByText("回头看")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "字幕" }));
  expect(screen.queryByText("回头看")).toBeNull();
  vi.spyOn(audio, "pause").mockImplementation(() => undefined);
  fireEvent.change(screen.getByRole("combobox", { name: "切换配乐" }), { target: { value: "1" } });
  expect(audio.getAttribute("src")).toContain("two.m4a");
  audio.currentTime = 0;
  fireEvent.loadedMetadata(audio);
  expect(audio.currentTime).toBeCloseTo(4.9);
  expect(screen.getByText("实机对照").getAttribute("href")).toBe("/game-capture?scene=G001");
  const zip = screen.getByRole("link", { name: "试片资料" });
  expect(zip).toHaveAttribute("download", "G001-review.zip");
  expect(decodeURIComponent(zip.getAttribute("href") || "")).toContain(path + "/G001-review.zip");
  expect(screen.queryByText("越界")).toBeNull();
  expect(screen.queryByText("不能下载")).toBeNull();
});

it("does not empty the sound track on live edits and restores the paused position when refreshed", () => {
  const master = { current: null as HTMLMediaElement | null };
  const notes = { audio: "mix.m4a", duration: 10, items: [{ title: "st1", image: "test.webp", t: 0, end: 10 }] };
  const view = (revision: number) => <StoryboardPlayer notes={notes} master={master} revision={revision}
    seek={vi.fn()} positionTarget={vi.fn()} update={vi.fn()} />;
  const { container, rerender } = render(view(1));
  const audio = container.querySelector("audio")!;
  const initial = audio.src;
  Object.defineProperty(audio, "readyState", { value: 4, configurable: true });
  fireEvent.play(audio);
  audio.currentTime = 3.711;
  rerender(view(2));
  rerender(view(3));
  expect(audio.src).toBe(initial);
  fireEvent.pause(audio);
  expect(audio.src).toContain("v=3");
  audio.currentTime = 0;
  fireEvent.loadedMetadata(audio);
  expect(audio.currentTime).toBeCloseTo(3.711, 3);
  fireEvent.play(audio);
  rerender(view(4));
  audio.currentTime = 10;
  Object.defineProperty(audio, "ended", { value: true, configurable: true });
  fireEvent.pause(audio);
  expect(audio.src).toContain("v=3");
  fireEvent.click(screen.getByRole("button", { name: "重新播放" }));
  expect(audio.src).toContain("v=4");
  const resume = vi.spyOn(audio, "play").mockResolvedValue(undefined);
  fireEvent.loadedMetadata(audio);
  expect(audio.currentTime).toBe(0);
  expect(resume).toHaveBeenCalledOnce();
});

it("opens a linked game scene in the dialogue-only rehearsal, including a specific shot", async () => {
  const path = "ai_videos/test/episodes/ep01";
  vi.mocked(fetchFile).mockResolvedValue(file({
    title: "两场排练", audio: "dry.m4a", duration: 14,
    chapters: [{ id: "s1", title: "卧房", t: 0 }, { id: "s2", title: "楼梯口", t: 5 }],
    items: [{ title: "st1 · 醒来", chapter: "s1", t: 0, end: 5 },
      { title: "st1 · 回廊", chapter: "s2", t: 5, end: 9 },
      { title: "st2 · 脚步", chapter: "s2", t: 9, end: 14 }],
  }));
  for (const [query, at] of [["&scene=s2", 5.05], ["&scene=s2&shot=st2", 9.05]] as const) {
    const view = render(<MemoryRouter initialEntries={["/episode-preview?path=" + path + "&audio=1" + query]}>
      <Routes><Route path="/episode-preview" element={<EpisodePreviewPage />} /></Routes>
    </MemoryRouter>);
    await waitFor(() => expect(view.container.querySelector("audio")).toBeTruthy());
    const audio = view.container.querySelector("audio")!;
    fireEvent.loadedMetadata(audio);
    expect(audio.currentTime).toBeCloseTo(at, 2);
    view.unmount();
  }
});

it("distinguishes identical shot numbers in different scenes when writing feedback", () => {
  const notes = { chapters: [{ id: "s1", title: "卧房", t: 0 }, { id: "s2", title: "回廊", t: 4 }],
    items: [{ chapter: "s1", title: "st1", t: 0, end: 4 }, { chapter: "s2", title: "st1", t: 4, end: 7 }] };
  const view = (now: number) => <StoryboardFeedback master={{ current: null }} notes={notes} now={now} setNow={vi.fn()} />;
  const { rerender } = render(view(0));
  fireEvent.click(screen.getByRole("button", { name: "写本镜意见" }));
  expect(screen.getByText("卧房 · st1")).toBeTruthy();
  rerender(view(4.1));
  expect(screen.getByText("回廊 · st1")).toBeTruthy();
});

it("keeps feedback on the matching exposure after a cutaway and a return to an earlier still", () => {
  const notes = { items: [{ title: "st13 · 担心", t: 3, end: 7, image: "face.png",
    frames: [{ t: 3, image: "face.png" }, { t: 4, image: "hand.png" }, { t: 5.1, image: "face.png" }] }] };
  const player = document.createElement("audio");
  const pause = vi.spyOn(player, "pause").mockImplementation(() => undefined);
  const update = vi.fn();
  const view = (now: number, id = "v1") => <StoryboardFeedback master={{ current: player }}
    notes={notes} now={now} setNow={update} storageId={id} />;
  const { rerender, unmount } = render(view(3.5));
  fireEvent.click(screen.getByRole("button", { name: "写本镜意见" }));
  expect(pause).toHaveBeenCalled();
  const input = () => screen.getByRole("textbox", { name: "本镜意见" });
  fireEvent.change(input(), { target: { value: "看眼神" } });
  rerender(view(5.5));
  expect(input()).toHaveValue("");
  fireEvent.change(input(), { target: { value: "留一拍" } });
  rerender(view(4.1));
  expect(input()).toHaveValue("");
  expect(screen.getByText("导出意见（2）")).toBeEnabled();
  fireEvent.click(screen.getByRole("button", { name: "0:05.100" }));
  expect(player.currentTime).toBeCloseTo(5.101, 3);
  expect(update).toHaveBeenCalledWith(player.currentTime);
  rerender(view(3.6));
  expect(input()).toHaveValue("看眼神");
  unmount();
  const next = render(view(5.5));
  fireEvent.click(screen.getByRole("button", { name: "写本镜意见（2）" }));
  expect(input()).toHaveValue("留一拍");
  next.unmount();
  render(view(5.5, "v2"));
  fireEvent.click(screen.getByRole("button", { name: "写本镜意见" }));
  expect(input()).toHaveValue("");
  sessionStorage.removeItem("storyboard-feedback:v1");
});
const file = (content: unknown) => ({ path: "x", content: JSON.stringify(content), etag: "e", size: 1, mtime: 1 }) as unknown as Awaited<ReturnType<typeof fetchFile>>;

it("opens an educational film without fetching filming or waiting for scene cuts", async () => {
  const network = vi.spyOn(globalThis, "fetch").mockImplementation(() => new Promise(() => {}));
  vi.mocked(fetchFile).mockImplementation(async path => {
    if (path === `${TOPIC}/preview.json`) return file({ title: "成片快速预览", video: `${TOPIC}/final/movie.mp4`, items: [] });
    return new Promise(() => {});
  });
  const { container } = render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}`]}>
    <Routes><Route path="/episode-preview" element={<EpisodePreviewPage />} /></Routes></MemoryRouter>);
  expect(await screen.findByText("成片快速预览")).toBeTruthy();
  expect(container.querySelector("video")?.getAttribute("src")).toContain("movie.mp4");
  expect(fetchFile).toHaveBeenCalledTimes(1);
  expect(network.mock.calls.some(([url]) => String(url).includes("/api/scene-cuts"))).toBe(false);
});

it("names the audio preview file and link per language (follow-up 359)", () => {
  expect(previewFile(TOPIC, null, true)).toBe(`${TOPIC}/audio_preview.json`);
  expect(previewFile(TOPIC, "en", true)).toBe(`${TOPIC}/audio_preview.en.json`);
  expect(previewFile(TOPIC, "en")).toBe(`${TOPIC}/preview.en.json`);
  expect(audioPreviewHref(TOPIC)).toBe(`/episode-preview?path=${encodeURIComponent(TOPIC)}&audio=1`);
  expect(audioPreviewHref(TOPIC, "en")).toContain("&lang=en");
});

it("plays the audio preview with scene and shot bars, the current board image and the spoken line", async () => {
  vi.mocked(fetchFile).mockImplementation(async path => {
    if (path === `${TOPIC}/audio_preview.json`) return file({
      title: "t01 · 音频预览", audio: `${TOPIC}/audio/preview/preview.m4a`, duration: 12,
      chapters: [{ id: "b1", title: "1 冷开场", t: 0 }, { id: "b2", title: "2 黑壳", t: 7 }],
      items: [{ t: 0, end: 7, title: "P01 · 冷开场", chapter: "b1", image: `${TOPIC}/storyboard/P01.png`, subtitle: "阿凯：就这么一片？" },
              { t: 7, end: 12, title: "P03 · 黑壳", chapter: "b2", image: `${TOPIC}/storyboard/P03.png` }],
      cues: [{ t: 0.6, end: 3, who: "阿凯", text: "就这么一片？" }],
    });
    throw new Error(`unexpected ${path}`);
  });
  const { container } = render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1`]}>
    <Routes><Route path="/episode-preview" element={<EpisodePreviewPage />} /></Routes></MemoryRouter>);
  expect(await screen.findByText(/音频预览 · tansuo · t01_inside_a_chip/)).toBeTruthy();
  expect(container.querySelector("audio")?.getAttribute("src")).toContain("preview.m4a");
  expect(container.querySelector("video")).toBeNull();
  expect(container.querySelectorAll(".ep-timeline .ep-seg")).toHaveLength(2);
  expect(screen.getAllByRole("tab").map(t => t.textContent)).toEqual(["0:00 1 冷开场", "0:07 2 黑壳"]);
  // 播放前第 0 秒：大图是第一镜的故事板
  expect(container.querySelector(".ep-audio-frame img")?.getAttribute("src")).toContain("P01.png");
});

it("shows a shot video with its poster while keeping the episode audio as the playback master", async () => {
  const play = vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
  const pause = vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => undefined);
  vi.mocked(fetchFile).mockImplementation(async path => {
    if (path === `${TOPIC}/audio_preview.json`) return file({
      title: "t01 · 音频预览", audio: `${TOPIC}/audio/preview/preview.m4a`, duration: 8,
      items: [{ t: 0, end: 8, title: "v6_04b · 芯片正在工作", image: `${TOPIC}/storyboard/vfx/chip_operating_zh.png`,
                video: `${TOPIC}/storyboard/vfx/chip_operating_zh.mp4` }],
    });
    throw new Error(`unexpected ${path}`);
  });
  const { container } = render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1`]}>
    <Routes><Route path="/episode-preview" element={<EpisodePreviewPage />} /></Routes></MemoryRouter>);
  const clip = await screen.findByLabelText<HTMLVideoElement>("v6_04b · 芯片正在工作");
  const master = container.querySelector("audio")!;
  expect(master.getAttribute("src")).toContain("preview.m4a");
  expect(clip.getAttribute("src")).toContain("chip_operating_zh.mp4");
  expect(clip.getAttribute("poster")).toContain("chip_operating_zh.png");
  expect(clip).toHaveProperty("muted", true);
  expect(clip).toHaveProperty("loop", false);
  expect(clip.hasAttribute("controls")).toBe(false);
  master.currentTime = 3;
  fireEvent.timeUpdate(master);
  await waitFor(() => expect(clip.currentTime).toBe(3));
  fireEvent.play(master);
  expect(play).toHaveBeenCalled();
  fireEvent.pause(master);
  expect(pause).toHaveBeenCalled();
});

it("says how to build the audio preview when there is none", async () => {
  vi.mocked(fetchFile).mockRejectedValue(new ApiError(404, "HTTP 404", null));
  render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1`]}>
    <Routes><Route path="/episode-preview" element={<EpisodePreviewPage />} /></Routes></MemoryRouter>);
  expect((await screen.findByRole("alert")).textContent).toContain("tools/audio_preview.py build");
  expect(fetchFile).toHaveBeenCalledTimes(1);
});

it("recovers from a dropped audio manifest request without asking for regeneration", async () => {
  vi.mocked(fetchFile).mockRejectedValueOnce(new TypeError("Failed to fetch"))
    .mockResolvedValue(file({ audio: "preview.m4a", title: "恢复试听" }));
  render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1&lang=en`]}><EpisodePreviewPage /></MemoryRouter>);
  expect(await screen.findByText("恢复试听")).toBeTruthy();
  expect(fetchFile).toHaveBeenCalledTimes(2);
  expect(fetchFile).toHaveBeenLastCalledWith(`${TOPIC}/audio_preview.en.json`);
});

it("limits automatic retries and lets the listener retry after a proxy outage", async () => {
  vi.mocked(fetchFile).mockRejectedValue(new ApiError(502, "HTTP 502", null));
  render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1`]}><EpisodePreviewPage /></MemoryRouter>);
  const alert = await screen.findByRole("alert", {}, {timeout: 2500});
  expect(alert.textContent).toContain("HTTP 502");
  expect(alert.textContent).not.toContain("build");
  expect(fetchFile).toHaveBeenCalledTimes(3);
  vi.mocked(fetchFile).mockResolvedValue(file({ audio: "preview.m4a", title: "恢复成功" }));
  fireEvent.click(screen.getByRole("button", {name: "重新读取音频预览"}));
  expect(await screen.findByText("恢复成功")).toBeTruthy();
});

it.each([["{", "格式错误"], ["{}", "缺少音轨路径"]])("distinguishes invalid manifest %s from a missing file", async (content, message) => {
  vi.mocked(fetchFile).mockResolvedValue({ ...file(null), content });
  render(<MemoryRouter initialEntries={[`/episode-preview?path=${TOPIC}&audio=1`]}><EpisodePreviewPage /></MemoryRouter>);
  expect((await screen.findByRole("alert")).textContent).toContain(message);
  expect(fetchFile).toHaveBeenCalledTimes(1);
});

it("lays out a non-drama storyboard like the filming page: scenes, cards, durations and a link to the audio preview", async () => {
  vi.mocked(fetchFile).mockImplementation(async path => {
    if (path === `${TOPIC}/storyboard/storyboard.json`) return file({
      title: "芯片 t01", lang: "zh", notes: ["台词是草稿"],
      scenes: [{ id: "b1", location: "冷开场", time: "比例尺 1 cm", purpose: "抛出问题", question: "放得下吗？", total: 13, shots: [
        { id: "P01", key: "P01", duration: 7, cast: ["林", "凯"], dialogue: [{ speaker: "阿凯", direction: "", text: "就这么一片？" }], action: "冷开场", beats: "", camera: "", blocking: "",
          image: { path: `${TOPIC}/storyboard/P01.png`, mtime: 5 }, framePrompt: "", packPrompt: "", shotDir: "" },
        { id: "P02", key: "P02", duration: 6, cast: [], dialogue: [], action: "缩小", beats: "", camera: "", blocking: "", image: null, framePrompt: "", packPrompt: "", shotDir: "" },
      ] }],
    });
    throw new Error(`unexpected ${path}`);
  });
  render(<MemoryRouter initialEntries={[`/storyboard-preview?path=${TOPIC}`]}>
    <Routes><Route path="/storyboard-preview" element={<StoryboardPreviewPage />} /></Routes></MemoryRouter>);
  const scene = await screen.findByRole("region", { name: "场次 b1" });
  expect(within(scene).getByText("问：放得下吗？")).toBeTruthy();
  const cards = within(scene).getAllByRole("listitem", { name: /^镜头 / });
  expect(cards.map(c => c.getAttribute("aria-label"))).toEqual(["镜头 P01", "镜头 P02"]);
  expect(within(cards[0]).getByText("7 秒")).toBeTruthy();
  expect(within(cards[1]).getByText("首帧待出")).toBeTruthy();
  expect(screen.getByRole("link", { name: "音频预览" }).getAttribute("href")).toContain("audio=1");
});

it("keeps the audio clock and shows only model inputs in reference mode, including on a backward seek", () => {
  const master = { current: null as HTMLMediaElement | null };
  const notes = { audio: "mix.m4a", duration: 10, items: [
    { title: "st1", image: "story.jpg", t: 0, end: 5, referencePacks: [
      { key: "s1_g1", kind: "main" as const, images: [{ tag: "@图片1", role: "定妆照", name: "店主", path: "actor.jpg" }] },
      { key: "s1_st1", kind: "cover" as const, images: [{ tag: "@图片1", role: "道具照", name: "长剑", path: "sword.jpg" }] },
    ] },
    { title: "st2", image: "story2.jpg", t: 5, end: 10 },
  ] };
  const requests = vi.spyOn(HTMLImageElement.prototype, "src", "set");
  const { container } = render(<StoryboardPlayer notes={notes} master={master} revision={4}
    seek={vi.fn()} positionTarget={vi.fn()} update={vi.fn()} />);
  expect(requests).not.toHaveBeenCalledWith(expect.stringContaining("actor.jpg"));
  const audio = container.querySelector("audio")!;
  audio.currentTime = 3;
  fireEvent.seeked(audio);
  fireEvent.click(screen.getByRole("button", { name: "模型参考" }));
  expect(container.querySelector("audio")).toBe(audio);
  expect(audio.currentTime).toBe(3);
  expect(screen.getByAltText("定妆照").getAttribute("src")).toContain("actor.jpg");
  expect(screen.queryByAltText("st1")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: /补镜/ }));
  expect(screen.getByAltText("道具照").getAttribute("src")).toContain("sword.jpg");
  audio.currentTime = 6;
  fireEvent.seeked(audio);
  expect(screen.getByText("本镜暂无参考图")).toBeTruthy();
  expect(container.querySelector(".sr-picture img")).toBeNull();
  audio.currentTime = 4;
  fireEvent.seeked(audio);
  expect(screen.getByAltText("定妆照")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "故事板" }));
  expect(screen.getByAltText("st1").getAttribute("src")).toContain("story.jpg");
  expect(audio.currentTime).toBe(4);
});

it("keeps the silent action takes on their own timeline and preserves the paused board", async () => {
  const path = "ai_videos/test/episodes/ep01/previews/test";
  const items = [{ title: "旋身", t: 0, end: 3 }, { title: "落地", t: 3, end: 5 }];
  vi.mocked(fetchFile).mockResolvedValue(file({
    kind: "storyboard", title: "早晨", duration: 9, audio: "one.m4a",
    items: [{ title: "st1 · 枕边", t: 0, end: 9, image: "a.png", referencePacks: [] }],
    motionStudy: { title: "预演", approved: true, fps: 24, description: "动作", clips: [
      { label: "连播", video: "all.mp4", duration: 5, items, note: "含声音" },
      { label: "B", video: "b.mp4", duration: 2, items: [{ ...items[1], t: 0, end: 2 }], note: "无声" }
    ] }
  }));
  const pause = vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => undefined);
  const { container } = render(<MemoryRouter initialEntries={["/episode-preview?path=" + path + "&audio=1&view=motion"]}>
    <EpisodePreviewPage /></MemoryRouter>);
  await screen.findByRole("heading", { name: "预演" });
  expect(screen.getByText("动作预演 · 动作已确认")).toBeInTheDocument();
  expect(screen.queryByRole("slider")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "定位到 落地" }));
  expect(container.querySelector("video")!.currentTime).toBe(3);
  fireEvent.click(screen.getByRole("button", { name: "上一帧" }));
  expect(container.querySelector("video")!.currentTime).toBeCloseTo(3 - 1/24);
  fireEvent.click(screen.getByRole("button", { name: "下一帧" }));
  expect(container.querySelector("video")!.currentTime).toBeCloseTo(3);
  fireEvent.click(screen.getByRole("button", { name: /B · 2.00/ }));
  expect(container.querySelector("video")!.src).toContain("b.mp4");
  expect(container.querySelector("video")!.currentTime).toBe(0);
  fireEvent.click(screen.getByRole("button", { name: "故事板" }));
  const el = container.querySelector("audio")!;
  el.currentTime = 7;
  fireEvent.timeUpdate(el);
  fireEvent.click(screen.getByRole("button", { name: "开场白模" }));
  expect(pause).toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "模型参考" }));
  expect(container.querySelector("audio")).toBe(el);
  expect(el.currentTime).toBe(7);
  expect(container.querySelector("video")).toBeNull();
  expect(screen.getByRole("button", { name: "模型参考" })).toHaveAttribute("aria-pressed", "true");
});
