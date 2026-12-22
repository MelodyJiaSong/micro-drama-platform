import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import GameCapturePage from "../src/components/gameCapture/GameCapturePage";
import { replayLink } from "../src/components/gameCapture/CaptureMedia";
import { clockTime, handoff, trialLinks, type Capture, type CaptureItem } from "../src/lib/gameCapture";

const scene = { id: "G001", title: "客栈卧房" };
const photo: CaptureItem = {
  id: "r01/m1", file: "r01/m1.png", kind: "image", title: "床边", at_ms: 150, note: "入口朝内",
  issue: "", sha256: "1".repeat(64), category: "space", source: "实录 A",
};
const line: CaptureItem = {
  ...photo, id: "r01/l", file: "r01/line.png", kind: "dialogue", title: "第 1 页",
  at_ms: 3010, speaker: "未署名", text: "窗外是谁？", category: "lines",
};
const dataset: Capture = {
  game: "测试游戏", edition: "测试版", scenes: [scene], scene, folder: "ai_videos/demo/0_research/game_capture/_internal/G001",
  status: "planned", revision: "4".repeat(64), start: "醒来", stop: "出门前", place: "客栈", map_ref: "",
  checks: [{ id: "space", kind: "image", label: "房间全景", hint: "靠窗", min_count: 1, conditional: false, count: 0,
    skip: "", covered: false, views: [] },
    { id: "lines", kind: "dialogue", label: "逐页对白", hint: "核对", min_count: 1, conditional: false, count: 0,
      skip: "", covered: false, views: [] }],
  items: [], samples: [{ ...photo, id: "samples/m.png", file: "samples/m.png" }], gaps: ["房间全景", "逐页对白"], blocked: [],
  next_batch: "r01", guide: "管理规范", prompt: "请只处理本场", scene_note: "", pending: false, batches: [], history: [],
};
function renderData(data: Capture, params = "") {
  const fetcher = vi.spyOn(globalThis, "fetch").mockImplementation(async () => new Response(JSON.stringify(data)));
  const view = render(<MemoryRouter initialEntries={["/game-capture?drama=ai_videos/demo&scene=G001" + params]}><GameCapturePage /></MemoryRouter>);
  return { fetcher, ...view };
}
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

it("loads just the checked cast photos for an embedded casting link", async () => {
  const casting = { folder: "test/v2", characters: "test", edition: "v2", originals: {}, roles: [
    { name: "侠女", character: "c2_侠女", subject: "侠女", caption: "正面试妆",
      options: [{ code: "Y11", trait: "英气", note: "平视", sha256: "a".repeat(64) }] },
  ] };
  const fetcher = vi.spyOn(globalThis, "fetch").mockImplementation(async () => new Response(JSON.stringify({ scene, casting })));
  render(<MemoryRouter initialEntries={["/drama?drama=ai_videos/demo&deck=game&scene=G001&view=casting"]}>
    <GameCapturePage embedded />
  </MemoryRouter>);
  expect(await screen.findByRole("button", { name: "查看 Y11 大图" })).toBeInTheDocument();
  expect(fetcher.mock.calls[0][0]).toBe("/api/game-capture/casting?drama=ai_videos%2Fdemo&scene=G001");
  expect(fetcher).toHaveBeenCalledTimes(1);
});

it("groups the chapter and place in the left nav and narrows dialogue by speaker without a write", async () => {
  const here = { ...scene, chapter: "第一关 · 余杭镇", place: "客栈" };
  const first = { ...line, speaker: "掌柜", title: "第一页" };
  const second = { ...line, id: "r01/l2", speaker: "伙计", title: "第二页", text: "这就去" };
  const { fetcher } = renderData({ ...dataset, scene: here, scenes: [here], items: [first, second], status: "review" }, "&category=lines");
  const nav = await screen.findByRole("navigation", { name: "游戏关卡与素材" });
  expect(within(nav).getByText("第一关 · 余杭镇")).toBeInTheDocument();
  expect(within(nav).getByText("客栈")).toBeInTheDocument();
  fireEvent.click(within(nav).getByRole("button", { name: /伙计/ }));
  expect(screen.getByRole("blockquote")).toHaveTextContent("这就去");
  expect(screen.queryByText("第一页")).toBeNull();
  expect(fetcher).toHaveBeenCalledTimes(1);
});

it("opens the linked scene in a two-scene trial without duplicating deep link parameters", () => {
  const trial = trialLinks("ai_videos/demo", {
    batch: "r01", actions: {}, adaptation: { episode: "ep01", preview: "demo", scene: "s2", links: {} },
  })!;
  for (const link of [trial.play, trial.board, trial.dry, trial.shot("st3")]) {
    expect(new URL(link, "http://localhost").searchParams.getAll("scene")).toEqual(["s2"]);
  }
  expect(new URL(trial.shot("st3"), "http://localhost").searchParams.get("shot")).toBe("st3");
});

it("seeks a phase on the batch's full recording and opens only linked trial shots", async () => {
  const record: CaptureItem = { ...photo, category: "record", kind: "video", id: "r01/master", at_ms: 100, end_ms: 8400, file: "r01/room.mp4" };
  const motion: CaptureItem = { ...record, category: "motion", title: "暗道", id: "r01/door", at_ms: 2500, end_ms: 6800 };
  const { fetcher } = renderData({ ...dataset, items: [record, motion], status: "review",
    continuity: { batch: "r01", actions: { door: { note: "关好暗板才起身", moments: [
      { frame: 30, file: "f30.png", label: "暗板合上", at_ms: 6900, sha256: "a".repeat(64) },
    ] } }, adaptation: { episode: "ep01", preview: "trial", scene: "s1", links: { door: ["st9"] } } },
  }, "&category=motion&item=r01%2Fdoor");
  const section = await screen.findByLabelText("实机与改编对照");
  expect(within(section).getByText("关好暗板才起身")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "有声试片" }).getAttribute("href")).toContain("audio=1&screen=1");
  expect(within(section).getByRole("link", { name: "st9" }).getAttribute("href")).toContain("scene=s1&shot=st9");
  expect(within(section).getByTitle("回看原片 · 暗板合上").getAttribute("href")).toContain("item=r01%2Fmaster&at=6900");
  expect(fetcher).toHaveBeenCalledTimes(1);
});

it("compares a single role before choosing and opens its matching dialogue portrait", async () => {
  const options = ["J1", "J2", "J3"].map(code => ({ code, trait: "笑眼", note: "讨酒", sha256: "a".repeat(64) }));
  const casting = {
    folder: "test/solo", characters: "characters", edition: "v1", download: "", originals: {},
    roles: [{ name: "酒剑仙", subject: "醉道士", character: "c6_醉道士", caption: "客栈", options }],
  };
  renderData({ ...dataset, casting, items: [line, { ...line, id: "r01/l2", speaker: "醉道士", text: "讨一口酒。" }] }, "&view=casting");
  const gallery = within(await screen.findByRole("region", { name: "人物试镜" }));
  fireEvent.click(gallery.getByRole("button", { name: "并排看" }));
  const modal = within(screen.getByRole("dialog"));
  expect(modal.getByLabelText("对照图 1")).toHaveValue("J1");
  expect(modal.getByLabelText("对照图 2")).toHaveValue("J2");
  fireEvent.click(modal.getByRole("button", { name: "关闭大图" }));
  expect(gallery.getByRole("button", { name: "复制选择" })).toBeDisabled();
  fireEvent.click(gallery.getByRole("button", { name: "实机人物" }));
  expect(screen.getByRole("blockquote")).toHaveTextContent("讨一口酒。");
});

it("selects one portrait per role, compares them and keeps casting separate from source review", async () => {
  const option = (code: string) => ({ code, trait: "少年", note: "笑", sha256: "a".repeat(64) });
  const casting = {
    folder: "test/v1", characters: "characters", edition: "v1", download: "test.zip", originals: {},
    roles: [
      { name: "伙计", subject: "伙计", character: "c1_伙计", caption: "客栈", options: [option("X1"), option("X2")] },
      { name: "婶婶", subject: "掌柜", character: "c2_掌柜", caption: "掌柜", options: [option("S1")] },
    ],
  };
  const { fetcher } = renderData({ ...dataset, casting }, "&view=casting");
  const root = await screen.findByRole("region", { name: "人物试镜" });
  const btn = (name: string) => within(root).getByRole("button", { name });
  expect(within(root).getAllByRole("img")).toHaveLength(3);
  expect(root).toHaveTextContent("第 1 轮 · 3 张试镜照");
  fireEvent.click(screen.getByRole("button", { name: /伙计\s*2/ }));
  expect(root).toHaveTextContent("第 1 轮 · 2 张试镜照");
  fireEvent.click(btn("并排看"));
  expect(screen.getByLabelText("对照图 1")).toHaveValue("X1");
  expect(screen.getByLabelText("对照图 2")).toHaveValue("X2");
  fireEvent.click(btn("关闭大图"));
  expect(within(root).getAllByRole("img")).toHaveLength(2);
  fireEvent.click(btn("全部角色"));
  expect(root).toHaveTextContent("第 1 轮 · 3 张试镜照");
  expect(btn("并排看")).toBeDisabled();
  fireEvent.click(btn("选择 X1"));
  fireEvent.click(btn("选择 X2"));
  expect(btn("选择 X1")).toHaveAttribute("aria-pressed", "false");
  fireEvent.click(btn("选择 S1"));
  fireEvent.click(btn("并排看"));
  const dialog = screen.getByRole("dialog");
  expect(within(dialog).getAllByRole("img")).toHaveLength(2);
  fireEvent.click(within(dialog).getByRole("button", { name: "关闭大图" }));
  expect(root).toHaveTextContent("伙计 X2 ＋ 婶婶 S1");
  expect(within(root).getByRole("link", { name: "下载原图包" })).toHaveAttribute("download", "test.zip");
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(fetcher.mock.calls[0][1]?.method).not.toBe("POST");
  localStorage.removeItem("casting:test/v1");
});

describe("按游戏场景采集与审阅", () => {
  it("keeps planning examples read-only and copies only this scene's handoff", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
    const { fetcher } = renderData(dataset);
    expect(await screen.findByRole("img", { name: "床边" })).toHaveAttribute("src", expect.stringContaining("samples%2Fm.png"));
    expect(screen.getByRole("progressbar")).toHaveValue(0);
    expect(screen.queryByRole("button", { name: "保留" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "复制采集提示词" }));
    expect(await screen.findByText("已复制提示词")).toBeInTheDocument();
    expect(writeText).toHaveBeenCalledWith(expect.stringContaining("G001/r01/"));
    expect(writeText).toHaveBeenCalledWith(expect.stringContaining("出门前"));
    fireEvent.click(screen.getByRole("button", { name: /本场素材/ }));
    expect(screen.getByText("等待首批素材")).toBeVisible();
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it("opens the live handoff link and returns to the same selected reference", async () => {
    renderData(dataset, "&panel=prompt&view=examples&item=samples%2Fm.png");
    expect(await screen.findByLabelText("本场采集提示词")).toHaveValue(handoff(dataset, "ai_videos/demo"));
    expect(screen.getByRole("dialog")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "关闭" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(screen.getByRole("img", { name: "床边" })).toBeVisible();
  });

  it("matches dialogue text and only writes a targeted retake with a reason", async () => {
    const data: Capture = { ...dataset, items: [photo, line], status: "review" };
    const { fetcher } = renderData(data);
    const search = await screen.findByRole("searchbox");
    fireEvent.change(search, { target: { value: "窗外" } });
    expect(screen.getByRole("img", { name: "第 1 页" })).toBeVisible();
    expect(screen.getByRole("blockquote")).toHaveTextContent("窗外是谁？");
    const single = screen.getByRole("region", { name: "单件审阅" });
    fireEvent.click(within(single).getByText("补采"));
    const save = within(single).getByText("保存补采要求");
    expect(save).toBeDisabled();
    fireEvent.change(within(single).getByLabelText("补采要求"), { target: { value: "补齐最后一个字" } });
    fetcher.mockResolvedValueOnce(new Response(JSON.stringify({ ...data, status: "retake", blocked: [line.id],
      items: [photo, { ...line, feedback: "补齐最后一个字", decision: "retake" }] })));
    fireEvent.click(save);
    expect(await screen.findByText(/已标记补采/)).toBeVisible();
    const post = fetcher.mock.calls.at(-1)!;
    expect(post[0]).toBe("/api/game-capture");
    expect(JSON.parse(String(post[1]?.body))).toEqual({ drama: "ai_videos/demo", scene: "G001", action: "retake",
      note: "补齐最后一个字", revision: dataset.revision, target: line.id });
    expect(screen.getByRole("button", { name: "整场通过" })).toBeDisabled();
  });

  it("binds native audio/video to their own files and does not fall back from a broken link", async () => {
    const data: Capture = { ...dataset, status: "collecting", items: [
      { ...photo, id: "r01/v", title: "出招", file: "r01/v.mp4", kind: "video" },
      { ...photo, id: "r01/a", title: "房间音乐", file: "r01/a.wav", kind: "audio" },
    ] };
    const { unmount } = renderData(data, "&item=r01%2Fa");
    expect(await screen.findByLabelText("房间音乐")).toHaveAttribute("src", expect.stringContaining("r01%2Fa.wav"));
    fireEvent.click(screen.getByRole("button", { name: "上一件" }));
    expect(await screen.findByLabelText("出招")).toHaveAttribute("src", expect.stringContaining("r01%2Fv.mp4"));
    unmount();
    renderData(data, "&item=r01%2Fmissing");
    expect(await screen.findByText("当前列表找不到这件素材")).toBeVisible();
    expect(screen.queryByLabelText("出招")).toBeNull();
  });

  it("keeps a requested adjacent preview separate from approval and earlier recordings", async () => {
    const spot = { ...photo, id: "r03/well", category: "streets", at_ms: 2300 };
    const clip = { ...photo, kind: "video" as const, at_ms: 1000, end_ms: 3000 };
    const data: Capture = { ...dataset, status: "review", review_after: "G000", items: [
      photo, { ...clip, id: "r01/hall", category: "record" },
      { ...clip, id: "r03/square", category: "ambient" }, spot,
    ] };
    renderData(data);
    expect(await screen.findByRole("button", { name: "整场通过" })).toBeDisabled();
    expect(screen.getByText(/请先通过 G000/)).toBeVisible();
    const params = new URLSearchParams(replayLink(new URLSearchParams(), data, spot)!);
    expect([params.get("category"), params.get("item"), params.get("at")]).toEqual(["ambient", "r03/square", "2300"]);
    expect(replayLink(params, data, { ...spot, at_ms: 3000 })).toBeNull();
  });

  it("shows a conflicted write and requires a fresh decision", async () => {
    const { fetcher } = renderData({ ...dataset, status: "review", items: [photo] });
    fireEvent.click(await screen.findByRole("button", { name: "整场通过" }));
    expect(fetcher.mock.calls).toHaveLength(1);
    fetcher.mockResolvedValueOnce(new Response(JSON.stringify({ detail: { message: "版本已变化" } }), { status: 409 }));
    fireEvent.click(screen.getByRole("button", { name: "确认整场通过" }));
    await waitFor(() => expect(screen.getByRole("alert")).toHaveTextContent("版本已变化"));
    expect(screen.getByText("待审阅")).toBeVisible();
  });

  it("does not carry a confirmation across a refresh while the user is deciding", async () => {
    const data: Capture = { ...dataset, status: "review", items: [photo] };
    const { fetcher } = renderData(data);
    fireEvent.click(await screen.findByRole("button", { name: "整场通过" }));
    fetcher.mockResolvedValueOnce(new Response(JSON.stringify({ ...data, revision: "b".repeat(64), items: [photo, line] })));
    fireEvent.click(screen.getByRole("button", { name: "刷新素材" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("素材或意见已更新");
    expect(screen.getByRole("button", { name: "确认整场通过" })).toBeDisabled();
    expect(fetcher.mock.calls).toHaveLength(2);
  });

  it("retains actionable gaps, ignores obsolete material, and uses genuine source time", () => {
    const result = handoff({ ...dataset, next_batch: "r02", status: "retake", scene_note: "多一个角度",
      items: [{ ...photo, decision: "retake", feedback: "补床脚" }, { ...line, decision: "retake", feedback: "过期", superseded: true }],
      batches: [{ id: "r01", resume: "门内", limits: "缺背面", date: "", source: "实机" }] }, "ai_videos/demo");
    for (const word of ["r02", "补床脚", "门内", "多一个角度", "缺背面"]) expect(result).toContain(word);
    expect(result).not.toContain("过期");
    expect(clockTime(68708)).toBe("01:08.708");
    expect(clockTime(3601000)).toBe("01:00:01.000");
  });
});
