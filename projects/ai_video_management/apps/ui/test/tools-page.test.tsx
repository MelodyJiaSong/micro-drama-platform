import { ToolsNav } from "../src/components/ToolsNav";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { ToolsPage } from "../src/components/ToolsPage";
import { initialOptions, normalizeOptions } from "../src/lib/toolWorkbench";
import type { ToolCatalog, ToolDefinition } from "../src/lib/toolWorkbench";

const tool: ToolDefinition = {
  tool_id: "tools.jimeng", name: "即梦七种创作入口", path: "tools/jimeng.py", category: "即梦与生成服务",
  summary: "即梦七种创作入口", details: "prepare 离线；submit 单次执行；query 查询和下载。",
  when_to_use: "需要生成时使用", cost: "以回执为准", usage: "python tools/jimeng.py --help",
  example: "python tools/jimeng.py modes", runnable: true, actions: ["modes", "prepare", "submit", "query"],
  support: "七类基础功能已实测", support_note: "未知结果只查原 ID。",
};
const localTool: ToolDefinition = { ...tool, tool_id: "tools.audience_check", name: "观众原则自检", path: "tools/audience_check.py", actions: ["help"], support: "可直接启动 CLI" };
const catalog: ToolCatalog = {
  tools: [tool, localTool], categories: ["即梦与生成服务", "审查与质检"], total: 2,
  authorization_phrase: "我确认本次提交可能消耗即梦积分，并已审阅请求参数。", login_required: false, login_hint: "请配置本机会话",
  session_state: "cached", session_server_verified: false, image_available: true,
};

function response(body: unknown, ok = true, status = 200): Response {
  return { ok, status, text: async () => JSON.stringify(body) } as Response;
}

afterEach(() => { cleanup(); sessionStorage.clear(); vi.unstubAllGlobals(); });

it("按创作能力展示并完成参数预览、人工确认和原任务查询", async () => {
  const calls: { url: string; body?: Record<string, unknown> }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    const payload = init?.body ? JSON.parse(String(init.body)) as Record<string, unknown> : undefined;
    calls.push({ url, body: payload });
    if (url.startsWith("/api/tools/history")) return response({ items: [], total: 0 });
    if (url === "/api/tools") return response(catalog);
    if (url === "/api/tools/run") return response({ tool_id: "tools.jimeng", action: "modes", exit_code: 0, stdout: "", stderr: "", duration_ms: 0,
      result: { modes: [{ mode: "video", model_key: "seedance", status: "live_completed", scope: "默认组合已实测", parameters: ["text"] }], known_gaps: ["通用上传"] } });
    if (url === "/api/tools/jimeng/prepare") return response({ operation: "prepare", mode: "video", submit_id: "12345678-1234-1234-1234-123456789012", sent: false,
      result: { submit_id: "12345678-1234-1234-1234-123456789012" }, target: ".audit/task/result.json", next_action: "尚未联网", warnings: ["默认组合已实测"] });
    if (url === "/api/tools/jimeng/submit") return response({ operation: "submit", mode: "video", submit_id: "12345678-1234-1234-1234-123456789012", sent: true,
      result: { submitted: true }, target: ".audit/task/result.json", next_action: "只查原 ID", warnings: [] });
    if (url === "/api/tools/jimeng/query") return response({ operation: "query", mode: "video", submit_id: "12345678-1234-1234-1234-123456789012", sent: true,
      result: { complete: true, status: 50 }, target: ".audit/task/result.json", next_action: "任务完成", warnings: [] });
    throw new Error(`unexpected ${url}`);
  }));
  render(<MemoryRouter initialEntries={["/tools?tool=tools.jimeng&mode=video"]}><ToolsNav /><ToolsPage /></MemoryRouter>);
  expect(await screen.findByRole("heading", { name: "视频生成", level: 2 })).toBeInTheDocument();
  expect(screen.queryByText("Cost / 成本")).not.toBeInTheDocument();
  expect(screen.queryByText("tools/audience_check.py")).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "预览生成参数" }));
  expect(await screen.findByText("已构造，尚未发送")).toBeInTheDocument();
  const submit = screen.getByRole("button", { name: "确认并提交一次（可能扣积分）" });
  expect(submit).toBeDisabled();
  const prepareCall = calls.find(call => call.url === "/api/tools/jimeng/prepare");
  expect(prepareCall?.body).toMatchObject({ mode: "video", options: { duration_s: 5, ratio: "9:16" } });
  fireEvent.click(screen.getByRole("checkbox", { name: /我确认本次提交/ }));
  expect(submit).toBeEnabled();
  fireEvent.click(submit);
  expect(await screen.findByText("提交回执")).toBeInTheDocument();
  fireEvent.click(screen.getAllByRole("button", { name: "查询同一任务", hidden: true })[0]);
  expect(await screen.findByText("原任务查询结果")).toBeInTheDocument();
  const queryCall = calls.find(call => call.url === "/api/tools/jimeng/query");
  expect(queryCall?.body).toMatchObject({ submit_id: "12345678-1234-1234-1234-123456789012", wait_s: 0, download: true });
});

it("未配置登录时保留离线能力并禁用联网按钮", async () => {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    if (url.startsWith("/api/tools/history")) return response({ items: [], total: 0 });
    if (url === "/api/tools") return response({ ...catalog, login_required: true, session_state: "missing" });
    if (url === "/api/tools/jimeng/prepare") return response({ operation: "prepare", mode: "video", submit_id: "12345678-1234-1234-1234-123456789012", sent: false,
      result: {}, target: ".audit/task/result.json", next_action: "尚未联网", warnings: [] });
    return response({});
  }));
  render(<MemoryRouter initialEntries={["/tools?tool=tools.jimeng&mode=video"]}><ToolsNav /><ToolsPage /></MemoryRouter>);
  expect((await screen.findAllByText("生成时自动连接即梦")).length).toBeGreaterThan(0);
  expect(screen.getAllByRole("button", { name: "查询同一任务", hidden: true })[0]).toBeDisabled();
  fireEvent.click(screen.getByRole("button", { name: "预览生成参数" }));
  expect(await screen.findByText("已构造，尚未发送")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "确认并提交一次（可能扣积分）" })).toBeDisabled();
});

it("全能配音的结构化输入不会与纯文本同时提交", () => {
  const values = { ...initialOptions("audio_omni"), unified_input: "{\"material_list\":[]}" };
  const options = normalizeOptions("audio_omni", values);
  expect(options.text).toBeUndefined();
  expect(options.unified_input).toEqual({ material_list: [] });
});

it("切换创作类型保留输入，修改参数使待提交预览失效", async () => {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    if (url.startsWith("/api/tools/history")) return response({ items: [], total: 0 });
    if (url === "/api/tools") return response(catalog);
    if (url === "/api/tools/run") return response({ result: {} });
    return response({ operation: "prepare", mode: "video", submit_id: "original", sent: false, result: {}, target: "test", next_action: "", warnings: [] });
  }));
  render(<MemoryRouter initialEntries={["/tools?mode=video"]}><ToolsNav /><ToolsPage /></MemoryRouter>);
  await screen.findByRole("heading", { name: "视频生成" });
  fireEvent.change(screen.getByLabelText("视频提示词"), { target: { value: "海边日出" } });
  fireEvent.click(screen.getByRole("button", { name: "预览生成参数" }));
  await screen.findByText("已构造，尚未发送");
  fireEvent.change(screen.getByLabelText("视频提示词"), { target: { value: "海边日落" } });
  expect(screen.queryByRole("button", { name: "确认并提交一次（可能扣积分）" })).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("link", { name: "生成图片" }));
  await screen.findByText("还没有此类型的生成记录，作品生成后会保存在这里。");
  fireEvent.click(screen.getByRole("link", { name: "生成视频" }));
  await screen.findByText("还没有此类型的生成记录，作品生成后会保存在这里。");
  expect(screen.getByLabelText("视频提示词")).toHaveValue("海边日落");
});

it("一次点击生成配音后自动查询并显示播放器，不重复提交", async () => {
  const calls: string[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    calls.push(url);
    if (url.startsWith("/api/tools/history")) return response({ items: [], total: 0 });
    if (url === "/api/tools") return response(catalog);
    if (url === "/api/tools/run") return response({ result: {} });
    if (url === "/api/tools/voice-models") return response({ default_model: "service-default", models: [
      { id: "service-default", name: "服务默认配音", provider: "remote", available: true, reason: "", modes: ["audio"], parameters: [],
        voices: [{ id: "service-voice", name: "服务音色" }] },
    ] });
    const operation = url.endsWith("prepare") ? "prepare" : url.endsWith("generate") ? "submit" : "query";
    return response({ operation, mode: "audio", submit_id: "voice-original", sent: operation !== "prepare", result: { complete: operation === "query" }, target: "test", next_action: "", warnings: [], artifacts: operation === "query" ? [{ kind: "audio", name: "voice.wav", submit_id: "voice-original" }] : [] });
  }));
  render(<MemoryRouter initialEntries={["/tools?mode=audio"]}><ToolsNav /><ToolsPage /></MemoryRouter>);
  const generate = await screen.findByRole("button", { name: "生成配音（可能扣积分）" });
  fireEvent.change(screen.getByLabelText("朗读文本"), { target: { value: "你好，这是工作台配音测试。" } });
  fireEvent.click(generate);
  expect(await screen.findByText("生成的音频", {}, { timeout: 4000 })).toBeInTheDocument();
  expect(calls.filter(url => url.endsWith("/generate"))).toHaveLength(1);
  expect(document.querySelector("audio")?.getAttribute("src")).toContain("voice-original");
});


it("只有审查打回后才切换到 ElevenLabs 配音", async () => {
  let generated: Record<string, unknown> | undefined;
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    if (url.startsWith("/api/tools/history")) return response({ items: [], total: 0 });
    if (url === "/api/tools") return response(catalog);
    if (url === "/api/tools/voice-models") return response({ default_model: "seed_audio", models: [
      { id: "seed_audio", name: "SeedAudio 1.0", provider: "jimeng", available: true, reason: "", modes: ["audio"], parameters: [],
        voices: [{ id: "jimeng-voice", name: "即梦音色" }] },
      { id: "eleven_v4", name: "ElevenLabs v4", provider: "elevenlabs", available: true, reason: "", modes: ["audio"], parameters: [],
        voices: [{ id: "eleven-voice", name: "Eleven 音色" }] },
    ] });
    if (url === "/api/tools/generate") {
      generated = JSON.parse(String(init?.body)) as Record<string, unknown>;
      return response({ operation: "submit", mode: "audio", submit_id: "review-voice", sent: true,
        result: { complete: true }, target: "test", next_action: "", warnings: [], artifacts: [] });
    }
    return response({});
  }));
  render(<MemoryRouter initialEntries={["/tools?mode=audio"]}><ToolsNav /><ToolsPage /></MemoryRouter>);
  const picker = await screen.findByLabelText("配音模型");
  await waitFor(() => expect(picker).toHaveValue("seed_audio"));
  expect(screen.getByRole("option", { name: "ElevenLabs v4" })).toBeDisabled();
  fireEvent.click(screen.getByLabelText("本条审查未通过，改用 ElevenLabs"));
  await waitFor(() => expect(picker).toHaveValue("eleven_v4"));
  fireEvent.click(screen.getByRole("button", { name: "生成配音（可能扣积分）" }));
  await waitFor(() => expect(generated).toBeDefined());
  expect(generated?.options).toMatchObject({ model: "eleven_v4", voice_id: "eleven-voice" });
});
