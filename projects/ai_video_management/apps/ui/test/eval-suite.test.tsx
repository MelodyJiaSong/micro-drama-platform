import { fireEvent, render, screen, within } from "@testing-library/react";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { EvalSuiteNav } from "../src/components/evals/EvalSuiteNav";
import { EvalSuitePage } from "../src/components/evals/EvalSuitePage";
import { EvalRunVerdict } from "../src/components/evals/EvalRunVerdict";
import { caseDiagram } from "../src/components/evals/EvalCaseFlow";
import { FLOW_SOURCES } from "../src/lib/evalCaseFlows";
import { CASE_CONTRACTS, EVAL_TEST_CASES, INDEPENDENT_CASES, EVAL_MODULES, FIRST_TEST_CASE, MATERIAL_LABELS_CASE, IMAGE_CASES, ST17_CASE, groupEvalRuns, type EvalRunDetails } from "../src/lib/evalSuite";

afterEach(() => vi.restoreAllMocks());

const definition = { id: "mvp", version: "1", name: "MVP fixture", focus_shot: "V01", defect_code: "image_dominance_insufficient", measurement_id: "area", description: "只检查目标镜头" };
function details(id: string): EvalRunDetails {
  return {
    run: { id, name: `运行 ${id}`, status: "completed", revision: 4, created_at: "2026-12-12T00:00:00Z", repetitions: 1, fingerprint: "sha", dataset: { id: "frozen", name: "冻结案例", version: "1", cases: [{ id: "review", name: "审查", input: "冻结任务", reference: "原依据" }] }, target: { name: "独立审查", version: "1", provider: "Codex", model: "未回报精确型号", tools: ["view_image"], notes: "真实记录", prompt: "实际prompt", parameters: {} }, trials: [{ id: "review:1", status: "completed", output: '{"verdict":"fail"}', trace: "", latency_ms: null, cost: null }] },
    report: { gate: "inconclusive", total: 1, planned: 1, submitted: 1, decided: 0, counts: { inconclusive: 1 }, decisions: [{ trial_id: "review:1", task: "detection", reason: "输出未报告V01", evidence_id: "e1", measurement_id: "area", status: "inconclusive", checks: [] }] }, evidence_status: "recorded",
    evidence_records: [{ id: "e1", run_id: id, trial_id: "review:1", run_revision: 4, output_sha256: "sha", capture_mode: "retrospective", recorded_at: "2026-12-12T01:00:00Z", output_source_id: "raw", observations: [{ id: "o1", shots: ["V11"], statement: "位置图偏小", viewer_effect: "手机难读", issue_code: null, source_id: "raw", pointer: "/issues/0", observer: "Codex", observed_at: null }], measurements: [{ id: "area", name: "照片占比", value: .25, unit: "fraction", status: "derived", method: "像素复核", formula: "w*h/(W*H)", inputs: {}, source_ids: ["raw"], limitations: [] }, { id: "cost", name: "费用", value: null, unit: "unknown", status: "not_measured", method: "未回报", formula: "", inputs: {}, source_ids: [], limitations: ["未知，不填0"] }], sources: [{ id: "raw", path: "ai_videos/edu_videos/response.json", sha256: "sha" }], notes: ["事后补录"] }],
    assessments: [{ id: "a1", kind: "regrade_existing_output", evidence_id: "e1", created_at: "2026-12-12T02:00:00Z", target_rerun: false, definition, definition_sha256: "rules", implementation_sha256: "code", status: "fail", checks: [{ id: "detection", name: "目标缺陷检出", status: "fail", evidence: "输出未报告V01" }] }],
  };
}
const runs = [
  { id: "old", name: "审查检出", created_at: "2026-12-11T15:00:00Z" },
  { id: "test", name: "审查检出", created_at: "2026-12-12T00:00:00Z" },
  { id: "middle", name: "审查检出", created_at: "2026-12-11T17:00:00Z" },
];
function mount(path: string) {
  return render(<MemoryRouter initialEntries={[path]}><EvalSuiteNav /><Routes><Route path="/evals" element={<EvalSuitePage />} /><Route path="/evals/:module" element={<EvalSuitePage />} /><Route path="/evals/:module/:caseId" element={<EvalSuitePage />} /></Routes></MemoryRouter>);
}
function mockRecords() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async url => {
    const path = String(url);
    return new Response(JSON.stringify(path === "/api/evals" ? { runs } : path.startsWith("/api/file") ? { content: '{"run_id":"test"}' } : details(path.split("/").at(-1)!)));
  });
}

function fixtureRequests(folder: string) {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async url => {
    const path = new URL(String(url), "http://localhost");
    const file = path.searchParams.get("path") ?? "";
    if (path.pathname !== "/api/file" || !file.startsWith(folder + "/") || file.includes("..")) {
      throw Error("读取了当前案例之外的文件");
    }
    const content = readFileSync(resolve(process.cwd(), "../../../..", file), "utf8");
    return new Response(JSON.stringify({content}));
  });
}

it("首页默认收起 Eval Suite，点击可展开并再次收起", () => {
  render(<MemoryRouter><EvalSuiteNav /></MemoryRouter>);
  const toggle = screen.getByRole("button", { name: "Eval Suite" });
  expect(toggle).toHaveAttribute("aria-expanded", "false");
  fireEvent.click(toggle);
  expect(screen.getByRole("link", {name:"总览"})).toHaveAttribute("href", "/evals");
  fireEvent.click(toggle);
  expect(screen.queryByRole("link", {name:"总览"})).toBeNull();
});

function requestedFiles(request: ReturnType<typeof fixtureRequests>) {
  return request.mock.calls.map(([url]) => new URL(String(url), "http://localhost").searchParams.get("path")).sort();
}

it("Test Case目录及子页只展示定义、对比和期望，即使带run参数也不读取执行记录", async () => {
  const folder = "ai_videos/_internal/eval_cases/elephant_visual_v1";
  const request = fixtureRequests(folder);
  mount("/evals/dataset?run=test");
  const nav = screen.getByRole("navigation", { name: "Eval Suite 导航" });
  expect(EVAL_MODULES.map(module => module.label)).toEqual(["Test Case", "Runner", "Report"]);
  expect(screen.getByRole("region", { name: "Test Case 案例库" })).toBeInTheDocument();
  expect(screen.getByText(/用例准入标准/)).toHaveTextContent(EVAL_TEST_CASES.length + " 条用例");
  expect(screen.getByText("阶段一 · 测量")).toBeInTheDocument();
  expect(screen.getByText(/仅适用于 9:16 竖屏内容。/)).toBeInTheDocument();
  expect(screen.queryByText(/执行记录：|评分历史|输入指纹/)).toBeNull();
  expect(screen.queryByRole("link", { name: "查看本次评测结果" })).toBeNull();
  expect(request).not.toHaveBeenCalled();
  fireEvent.click(within(nav).getByRole("link", { name: FIRST_TEST_CASE.label }));
  await screen.findByRole("region", {name: "Test Case 定义"});
  expect(screen.getByText(/评分复核 · 审查检出/)).toBeInTheDocument();
  expect(screen.queryByText(/评分复核 · 制作结果/)).toBeNull();
  expect(screen.getByRole("table", { name: "逐项判定" })).toHaveTextContent("25.06%");
  expect(screen.getByRole("heading", { name: "错误" })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "正确" })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "Expectation · 期望行为" })).toBeInTheDocument();
  expect(screen.getByText(/其他画幅不适用本规则/)).toBeInTheDocument();
  const images = screen.getAllByRole("img");
  expect(images).toHaveLength(2);
  expect(images[0].getAttribute("src")).toContain("layout.png");
  expect(images[1].getAttribute("src")).toContain("V01.png");
  expect(screen.getByText(/共 2 张图。图一（正例）/)).toBeVisible();
  const flow = caseDiagram(FIRST_TEST_CASE);
  expect(flow.displayOnly.map(x => x.title)).toEqual(["图一 · 正例"]);
  expect(flow.steps[0].input.map(x => [x.id, x.title])).toEqual([[2, "图二 · 反例"]]);
  expect(document.querySelector("article")).not.toHaveTextContent(/13\s*张|现场原照/);
  expect(screen.queryByText(/执行记录：|评分历史|输入指纹/)).toBeNull();
  expect(document.querySelector('form, input, select, button:not(.case-flow button[type="button"], .test-case-nav > button[aria-expanded])')).toBeNull();
  expect(requestedFiles(request)).toEqual([folder + "/guide.json"]);
});

it("第二个案例独立加载定义，不读run；禁止正文素材提示且限定首尾独立提醒页例外", async () => {
  const folder = MATERIAL_LABELS_CASE.definitionPath.slice(0, -10);
  const request = fixtureRequests(folder);
  mount("/evals/dataset?run=ignored");
  const nav = screen.getByRole("navigation", { name: "Eval Suite 导航" });
  fireEvent.click(within(nav).getByRole("link", { name: MATERIAL_LABELS_CASE.label }));
  await screen.findByRole("region", { name: "Test Case 定义" });
  expect(screen.getByText(/只能放在片头或片尾专门提醒观众的独立页面/)).toBeInTheDocument();
  expect(screen.getByText(/本例适用于所有画幅/)).toBeInTheDocument();
  expect(screen.getByText(/即使这句话出现在开头，也属于正文叠字/)).toBeInTheDocument();
  expect(screen.getByText(/本片未观察到“AI生成图”/)).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "错误" })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "正确" })).toBeInTheDocument();
  expect(screen.getByText(/片尾仍在讲解拼合图/)).toBeInTheDocument();
  expect(screen.queryByRole("region", { name: "运行详情" })).toBeNull();
  expect(requestedFiles(request)).toEqual([MATERIAL_LABELS_CASE.definitionPath, folder + "/guide.json"]);
  expect(document.querySelectorAll(".test-case-comparison img")).toHaveLength(2);
});

it("按北京时间分组和倒序展示全部运行，不合并同名运行，也不修改原始列表", () => {
  const original = JSON.stringify(runs);
  const groups = groupEvalRuns([...runs, { id: "unknown", name: "未知", created_at: "invalid" }]);
  expect(groups.map(group => group.date)).toEqual(["2026-12-12", "2026-12-11", "日期未知"]);
  expect(groups[0].runs.map(run => run.id)).toEqual(["test", "middle"]);
  expect(JSON.stringify(runs)).toBe(original);
});

it("Runner先选择日期下的运行，再读取指定记录；配置、观察、测量、评分与报告绑定同一run", async () => {
  const request = mockRecords();
  mount("/evals/runner");
  const nav = screen.getByRole("navigation", { name: "Eval Suite 导航" });
  await screen.findByRole("link", { name: /08:00:00 · 审查检出 test/ });
  expect(screen.queryByRole("region", { name: "运行详情" })).toBeNull();
  expect(request.mock.calls.map(([url]) => url)).toEqual(["/api/evals"]);
  const folder = screen.getByText("2026-12-12").closest("details")!;
  expect(within(folder).getAllByRole("link")).toHaveLength(2);
  const old = within(nav).getByRole("link", { name: /23:00:00 · 审查检出 old/ });
  fireEvent.click(old);
  await screen.findByRole("heading", { name: "运行 old" });
  expect(old).toHaveAttribute("aria-current", "page");
  fireEvent.click(within(nav).getByRole("link", { name: /08:00:00 · 审查检出 test/ }));
  await screen.findByRole("heading", { name: "运行 test" });
  expect(screen.queryByRole("heading", { name: "运行 old" })).toBeNull();
  const verdict = screen.getByRole("region", { name: "评测结论" });
  expect(within(verdict).getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeInTheDocument();
  expect(within(verdict).getByText("输出未报告V01")).toBeInTheDocument();
  expect(within(verdict).getByText(/25.00%/)).toBeInTheDocument();
  const scoring = screen.getByRole("region", { name: "评分依据" });
  expect(verdict.compareDocumentPosition(scoring) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  const config = screen.getByText("运行配置与原始记录");
  expect(config.closest("details")).not.toHaveAttribute("open");
  fireEvent.click(config);
  expect(screen.getByText("未回报精确型号")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "Observations · 实际观察（1）" })).toBeInTheDocument();
  expect(screen.getByText("0.25")).toBeInTheDocument();
  const costRow = screen.getByText("费用", { exact: true }).closest("tr")!;
  expect(within(costRow).getAllByText("未测").length).toBeGreaterThan(0);
  expect(within(costRow).queryByText("0", { exact: true })).toBeNull();
  fireEvent.click(screen.getByText("评分规则、版本与历史"));
  expect(screen.getByRole("heading", { name: "MVP fixture · v1" })).toBeInTheDocument();
  const report = screen.getByRole("link", { name: "查看本次报告" });
  expect(report).toHaveAttribute("href", "/evals/report?run=test");
  fireEvent.click(report);
  await screen.findByRole("heading", { name: "INCONCLUSIVE · 无法判定" });
  expect(screen.getByText("原始输出")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "查看 observation 和 measurement" })).toHaveAttribute("href", "/evals/runner/test");
  expect(request.mock.calls.every(([, options]) => !options?.method || options.method === "GET")).toBe(true);
  expect(request.mock.calls.some(([url]) => String(url).startsWith("/api/file"))).toBe(false);
});

it.each(["pass", "not_applicable", "invalid"])("首页明确显示%s，不把其他状态伪装成PASS或FAIL", status => {
  const fixture = details("test");
  fixture.report.gate = status;
  fixture.report.decisions[0].status = status;
  fixture.assessments[0].checks[0].status = status;
  render(<EvalRunVerdict data={fixture} />);
  const labels: Record<string, string> = { pass: "PASS · 通过", not_applicable: "NOT_APPLICABLE · 不适用", invalid: "INVALID · 记录失效" };
  expect(screen.getByRole("heading", { name: labels[status] })).toBeInTheDocument();
  expect(screen.queryByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeNull();
});

it("缺少当前评分时保持待审，不沿用历史PASS；摘要测量绑定评分引用的证据", () => {
  const fixture = details("test");
  const unrelated = { ...fixture.evidence_records[0], id: "unrelated", measurements: [{ ...fixture.evidence_records[0].measurements[0], value: .99 }] };
  fixture.evidence_records.push(unrelated);
  const view = render(<EvalRunVerdict data={fixture} />);
  expect(screen.getByText(/25.00%/)).toBeInTheDocument();
  expect(screen.queryByText(/99.00%/)).toBeNull();
  fixture.assessments = [];
  fixture.report.decisions[0].evidence_id = undefined;
  view.rerender(<EvalRunVerdict data={fixture} />);
  expect(screen.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeInTheDocument();
  expect(screen.queryByRole("heading", { name: "PASS · 通过" })).toBeNull();
});

it("指定运行读取失败时明确报错，不回退到最近一次记录", async () => {
  const request = vi.spyOn(globalThis, "fetch").mockImplementation(async url => String(url) === "/api/evals" ? new Response('{"runs":[]}') : new Response("missing", { status: 404 }));
  mount("/evals/runner/missing?run=test");
  await screen.findByRole("alert");
  expect(screen.getByRole("alert")).toHaveTextContent("读取执行记录失败");
  expect(screen.queryByRole("region", { name: "运行详情" })).toBeNull();
  expect(request.mock.calls.map(([url]) => url)).toContain("/api/evals/runs/missing");
  expect(request.mock.calls.some(([url]) => String(url).includes("/runs/test") || String(url).startsWith("/api/file"))).toBe(false);
});

it("Report默认打开API最新运行；素材提示验收使用自己的案例、判定语义和观察文字", async () => {
  const fixture = details("material");
  fixture.run.dataset.id = "no_material_labels_v1";
  fixture.run.target.parameters.case_path = MATERIAL_LABELS_CASE.path;
  fixture.run.target.notes = "本轮验收已有视频，未重新生成。";
  fixture.run.trials[0].output = JSON.stringify({ verdict: "fail", issues: [{ visible_text: "真实拼合图", time_range: "16.5秒" }] });
  fixture.report.decisions[0].task = "acceptance";
  fixture.report.decisions[0].measurement_id = "count";
  fixture.assessments[0].kind = "reviewed_run";
  fixture.assessments[0].definition.measurement_id = "count";
  fixture.evidence_records[0].measurements[0] = { ...fixture.evidence_records[0].measurements[0], id: "count", name: "已确认正文违规镜头数（下限）", value: 6, unit: "镜头" };
  const request = vi.spyOn(globalThis, "fetch").mockImplementation(async url => new Response(JSON.stringify(String(url) === "/api/evals" ? { runs: [{ id: "material", name: "本轮", created_at: "2026-12-12T10:00:00Z" }] } : fixture)));
  mount("/evals/report");
  await screen.findByRole("heading", { name: "INCONCLUSIVE · 无法判定" });
  expect(screen.getByText(/报告标记 6 镜头/)).toBeInTheDocument();
  expect(screen.queryByText(/原规则历史结果|缺陷必须定位到V01/)).toBeNull();
  expect(screen.getByRole("link", { name: "查看案例评分标准" })).toHaveAttribute("href", MATERIAL_LABELS_CASE.path);
  fireEvent.click(screen.getByRole("link", { name: "查看 observation 和 measurement" }));
  await screen.findByRole("region", { name: "运行详情" });
  expect(screen.getByText("真实拼合图", { exact: true })).toBeInTheDocument();
  expect(screen.getByText("16.5秒", { exact: true })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "查看 Test Case 与 Expectation" })).toHaveAttribute("href", MATERIAL_LABELS_CASE.path);
  expect(request.mock.calls.some(([url]) => String(url).startsWith("/api/file"))).toBe(false);
});

it("拒绝不完整执行清单，最后一份历史通过不能决定整轮结果", () => {
  const fixture = details("multi");
  fixture.assessments[0].status = "pass";
  fixture.report.gate = "pass";
  fixture.run.trials.push({ ...fixture.run.trials[0], id: "review:2" });
  render(<EvalRunVerdict data={fixture} />);
  expect(screen.getByRole("heading", { name: "INVALID · 记录失效" })).toBeInTheDocument();
});

it("制作输出为纯文本时不套用视觉检出模板", async () => {
  const fixture = details("plain");
  fixture.run.trials[0].output = "只记录一段原始文本";
  fixture.report.decisions[0] = { trial_id: "review:1", task: "production", status: "inconclusive", reason: "没有自动评分", checks: [] };
  fixture.assessments = [];
  fixture.evidence_records = [];
  vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify(fixture)));
  mount("/evals/report?run=plain");
  await screen.findByText("只记录一段原始文本");
  expect(screen.queryByText(/V01/)).toBeNull();
});

it("ST17 独立展示冻结首帧、握柄局部和严格检出标准，不读运行结果", async () => {
  const folder = ST17_CASE.definitionPath.slice(0, -10);
  const request = fixtureRequests(folder);
  mount("/evals/dataset");
  fireEvent.click(within(screen.getByRole("region", { name: "Test Case 案例库" })).getByRole("link", { name: ST17_CASE.label }));
  expect(await screen.findByText(/未指出手指或掌面朝向/)).toBeInTheDocument();
  expect(screen.getByAltText("持铲人转身回望").getAttribute("src")).toContain("st17_v1");
  expect(document.querySelector('svg[aria-label*="手指、手腕"]')).toBeInTheDocument();
  expect(requestedFiles(request)).toEqual([ST17_CASE.definitionPath, folder + "/definition/rubric.json", folder + "/guide.json"]);
  expect(screen.getAllByText("关键项")).toHaveLength(4);
  expect(within(screen.getByRole("table", {name: "观察与分档"})).getByText("握持方向")).toBeInTheDocument();
});

const rubricRule = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", "specs/development/ai_video_management/_internal/eval_suite/cases/st17_v1/rubric.json"), "utf-8"));

it.each(["/evals/runner/st17", "/evals/report?run=st17"])("多维评分与正式判定分列 %s", async path => {
  const fixture = details("st17");
  fixture.rubric = { records: [{
    id: "sample", created_at: fixture.run.created_at, definition: rubricRule,
    result: { status: "partial", score: 60, critical_gate: "fail", failed: ["fingers", "cause"], unknown: [] },
    review: { trial_id: "review:1", reviewer: "测试", ratings: rubricRule.dimensions.map(({ id }: {id: string}) => ({
      id, score: ["fingers", "cause"].includes(id) ? 0 : 2, reason: "逐项理由", quote: "原始证据"
    })) }
  }] };
  vi.spyOn(globalThis, "fetch").mockImplementation(async url =>
    new Response(JSON.stringify(String(url) === "/api/evals" ? { runs: [] } : fixture)));
  mount(path);
  expect(await screen.findByText("60 / 100 · 部分命中")).toBeInTheDocument();
  expect(screen.getByText(/关键项未达标 · 握持方向、因果推理/)).toBeInTheDocument();
  expect(screen.getAllByText("原始证据")).toHaveLength(6);
  expect(screen.getByText(/INCONCLUSIVE · 无法判定/)).toBeInTheDocument();
});

it.each(IMAGE_CASES)("手部自审展示原图和对应的关键标准 $path", async item => {
  const root = resolve(process.cwd(), "../../../..");
  const content = readFileSync(resolve(root, item.definitionPath), "utf8");
  const {id} = JSON.parse(content);
  fixtureRequests(item.definitionPath.slice(0,-10));
  mount(item.path);
  expect(await screen.findByAltText(item.label)).toHaveAttribute("src", expect.stringContaining(id + "%2FB.png"));
  if (item.id === "TC-0004") {
    const pair = within(screen.getByRole("region", {name: "正确与错误对照"}));
    expect(pair.getAllByRole("img")).toHaveLength(2);
    for (const [name, path, stamp] of [["A", "ep1_s1_g4_3d340637.mp4", "1.5"], ["B", "st2_v2/source.mp4", "9.458"]]) {
      const link = screen.getByRole("link", {name:new RegExp("图 " + name + " 原视频")});
      const source = new URL(link.getAttribute("href")!, "http://localhost");
      expect(source.searchParams.get("path")?.endsWith(path)).toBe(true);
      expect(source.hash).toBe("#t=" + stamp);
    }
    expect(pair.getByAltText("贴床侧右前臂从被沿伸出")).toHaveAttribute("src", expect.stringContaining(id + "%2FA.png"));
    expect(pair.getByRole("heading", {name:"正确"})).toBeVisible();
    expect(pair.getByRole("heading", {name:"错误"})).toBeVisible();
    expect(within(screen.getByRole("table", {name: "观察与分档"})).getByText("右臂缺失感")).toBeInTheDocument();
    expect(within(screen.getByRole("table", {name: "观察与分档"})).getByText("遮挡可信度")).toBeInTheDocument();
  } else expect(screen.getByAltText("图 A 拍前参考，两只手已接触")).toHaveAttribute("src", expect.stringContaining(id + "%2FA.png"));
  expect(screen.getAllByText("关键项")).toHaveLength(item.id === "TC-0004" ? 5 : 4);
});

it.each(["st5", "st2", "resting-arm", "spatula-grip", "no-material-labels"])("未登记地址 %s 不能选择用例", slug => {
  mount("/evals/dataset/" + slug);
  expect(screen.getByRole("region", {name: "Test Case 案例库"})).toBeInTheDocument();
  expect(screen.queryByRole("link", {name: /ST5/})).toBeNull();
});

it("每个冻结用例独占左栏入口，图、定义、脚本压缩包都在自己的目录", () => {
  mount("/evals/dataset");
  const nav = within(screen.getByRole("navigation", {name:"Eval Suite 导航"}));
  const roots = new Set<string>();
  for (const entry of INDEPENDENT_CASES) {
    expect(nav.getByRole("link", {name:entry.label})).toHaveAttribute("href", entry.path);
    expect(roots.has(entry.folder)).toBe(false);
    roots.add(entry.folder);
    const base = resolve(process.cwd(),"../../../..",entry.folder);
    const report = JSON.parse(readFileSync(resolve(base,"case.json"),"utf8"));
    const hashes = JSON.parse(readFileSync(resolve(base,"manifest.json"),"utf8"));
    expect(report.id).toBe(entry.slug);
    for(const f of [report.before.image,report.after.image,"run.py","before/input.json","after/input.json"]){
      expect(resolve(base,f).startsWith(base)).toBe(true);
      expect(hashes[f]).toMatch(/^[0-9a-f]{64}$/);
    }
  }
  expect(roots.size).toBe(INDEPENDENT_CASES.length);
  expect(roots.has("ai_videos/_internal/eval_cases/pack-files")).toBe(true);
});

it.each(INDEPENDENT_CASES)("用例 $slug 单独说明问题和判定标准，证据与输入不跨目录", async item => {
  const requests = fixtureRequests(item.folder);
  mount(item.path);
  const guide = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", item.folder, "guide.json"), "utf8"));
  const view = await screen.findByRole("region", {name:"Test Case 定义"});
  const snapshot = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", item.folder, "case.json"), "utf8"));
  for (const side of ["before", "after"]) {
    if (!snapshot[side].prompt) continue;
    const column = document.querySelector(side === "after" ? ".example-correct" : ".example-wrong")!;
    const original = column.querySelector(".case-prompt")!;
    expect(original).toBeVisible();
    expect(original.closest("details")).toBeNull();
    expect(original.textContent).toBe(snapshot[side].prompt);
  }
  fireEvent.click(screen.getByText(/样本背景与输入/));
  expect(screen.getByRole("heading", {name:"问题在哪里"})).toBeInTheDocument();
  expect(screen.getByText(guide.problem)).toBeInTheDocument();
  expect(screen.getByRole("heading", {name: item.label})).toBeInTheDocument();
  expect(screen.getByText(item.summary)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "用例永久链接 " + item.id })).toHaveAttribute("href", item.path);
  if (item.subject === "prompt") {
    expect(document.querySelectorAll(".case-prompt")).toHaveLength(2);
    for (const img of document.querySelectorAll(".case-evidence")) expect(img.closest("details")).not.toHaveAttribute("open");
  }
  if (item.subject === "image") expect(document.querySelectorAll(".case-prompt")).toHaveLength(0);
  if (guide.task === item.label) {
    expect(screen.getByRole("heading", { level: 1, name: guide.task })).toBeVisible();
    expect(screen.getByRole("link", { name: guide.task, current: "page" })).toHaveAttribute("href", item.path);
    expect(screen.queryByText("样本任务")).not.toBeInTheDocument();
  } else {
    expect(screen.getByText(guide.task)).toBeInTheDocument();
  }
  if (["set-match", "prop-chroma", "fixed-aperture", "face-across-cut", "support-contact", "cue-lost", "cue-spill", "pulse-held", "appearance-slot", "grip-side", "bag-side", "relative-height", "fixed-pair", "debris-reset", "path-insert", "guide-spill"].includes(item.slug)) {
    expect(screen.getAllByText("基准画面")).toHaveLength(2);
    expect(screen.getAllByText("待测画面")).toHaveLength(2);
    for (const side of ["before", "after"]) {
      const img = screen.getByRole("img", { name: item.label + (side === "before" ? "负例" : "正例") + "基准画面" });
      expect(new URL((img as HTMLImageElement).src, "http://localhost").searchParams.get("path")).toBe(item.folder + "/" + side + "/reference.png");
    }
  }
  expect(screen.getByText(guide.inputs)).toBeInTheDocument();
  const hashes = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", item.folder, "manifest.json"), "utf8"));
  for (const key of ["before","after"]) {
    const path = guide.images[key];
    expect(path.startsWith(key + "/")).toBe(true);
    expect(hashes[path]).toMatch(/^[0-9a-f]{64}$/);
    const images = Array.from(document.querySelectorAll<HTMLImageElement>(".case-evidence"),
      image => new URL(image.src, "http://localhost").searchParams.get("path"));
    expect(images).toContain(item.folder + "/" + path);
  }
  if (item.slug === "asset-origin") {
    for (const side of ["after", "before"]) {
      const column = document.querySelector(side === "after" ? ".example-correct" : ".example-wrong")!;
      const figures = column.querySelectorAll("figure");
      const input = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", item.folder, side, "input.json"), "utf8"));
      expect(figures).toHaveLength(2);
      for (const [i, figure] of Array.from(figures).entries()) {
        const ref = input.refs[i];
        const img = figure.querySelector("img")!;
        expect(img).toBeVisible();
        expect(img.closest("details")).toBeNull();
        expect(figure).toHaveTextContent(i === 0 ? "图一 · 定妆照" : "图二 · 站位图");
        expect(new URL(img.src, "http://localhost").searchParams.get("path")).toBe(item.folder + "/" + side + "/pack/" + ref.file);
        expect(figure.querySelector("a")!.href).toBe(img.src);
        expect(figure.querySelector("strong")).toHaveTextContent(ref.use === "identity" ? "人物外貌" : "两人站位");
        expect(figure.querySelector("span")).toHaveTextContent(i === 0 ? "人物外貌" : "两人站位");
      }
    }
    expect(guide.images.before).toBe("before/pack/second.png");
    expect(guide.images.after).toBe("after/pack/second.png");
    expect(guide.problem).toContain("白、绿人偶");
    expect(guide.positive).toContain("真人分镜仍可播放");
  }
  if (item.subject === "prompt") {
    expect(screen.getAllByText("查看提示词示意图（不计分）")).toHaveLength(2);
    expect(screen.queryByText("查看改名后混入的图片")).toBeNull();
  }
  if (item.slug === "board-disguise") {
    expect(guide.images.before).toBe("before/pack/extra/costume.webp");
    expect(guide.images.after).toBe("after/review/player.webp");
    expect(guide.problem).toContain("真人分镜在两边都供导演审看");
  }
  expect(view).toHaveTextContent("Expectation · 期望行为");
  expect(view).toHaveTextContent("Rubric · 评分标准");
  expect(view).toHaveTextContent(guide.limits);
  expect(view).toHaveTextContent(guide.validator ? guide.decision : "验证器按上方分档计分");
  expect(guide.rubric.length).toBeGreaterThanOrEqual(2);
  for (const r of guide.rubric) {
    for (const text of [r.standard, r.before, r.after]) expect(view).toHaveTextContent(text);
  }
  expect(JSON.stringify({...guide,literal:undefined})).not.toMatch(/仙剑奇侠传|李逍遥|李大娘|酒剑仙|(?:ep|st)\d+|第[一二三四五六七八九十0-9]+[集镜场]/i);
  expect(requestedFiles(requests)).toEqual([item.folder + "/case.json", item.folder + "/guide.json"]);
  const href = within(view).getByRole("link", {name: "下载本例说明与独立材料"}).getAttribute("href")!;
  expect(new URL(href,"http://localhost").searchParams.get("path")).toBe(item.folder+"/case.zip");
});

it.each([ST17_CASE, ...IMAGE_CASES])("编号地址 $path 按问题命名，评分与独立副本一致", async item => {
  const folder = item.definitionPath.slice(0,-10);
  fixtureRequests(folder);
  mount(item.path);
  await screen.findByRole("heading", {name: "Rubric · 评分标准"});
  expect(within(screen.getByRole("navigation", {name:"Eval Suite 导航"})).getByRole("link", {name:item.label})).toHaveAttribute("aria-current","page");
  expect(item.path + item.label).not.toMatch(/st\d+/i);
  const read = (name: string) => JSON.parse(readFileSync(resolve(process.cwd(), "../../../..", folder, name), "utf8"));
  const original = JSON.stringify(read("definition/rubric.json").dimensions)
    .replaceAll("李大娘", "持铲人").replaceAll("逍遥", "侧卧者");
  expect(read("guide.json").rubric).toEqual(JSON.parse(original));
  expect(screen.getByRole("region", {name: "Test Case 定义"})).toHaveTextContent("85 分");
});

it("本例说明被错配到其他用例时不能显示为当前规则", async () => {
  const [item, other] = INDEPENDENT_CASES;
  vi.spyOn(globalThis, "fetch").mockImplementation(async url => {
    const path = decodeURIComponent(String(url)).endsWith("guide.json")
      ? other.folder + "/guide.json" : item.folder + "/case.json";
    const content = readFileSync(resolve(process.cwd(),"../../../..",path),"utf8");
    return new Response(JSON.stringify({content}));
  });
  mount(item.path);
  expect(await screen.findByRole("alert")).toHaveTextContent("无法核对");
  expect(screen.queryByRole("table")).toBeNull();
});

it("每个通用定义拥有唯一 ID、主测对象与直达页", () => {
  expect(new Set(EVAL_TEST_CASES.map(item => item.path)).size).toEqual(EVAL_TEST_CASES.length);
  expect(new Set(CASE_CONTRACTS.map(item => item.id)).size).toEqual(EVAL_TEST_CASES.length);
  for (const item of EVAL_TEST_CASES) {
    expect(item.path).toMatch(/^\/evals\/dataset\/TC-\d{4,}$/);
    expect(item.subject).toBeTruthy();
  }
});

it("共用样本的制作命题可单独定位", () => {
  mount("/evals/dataset/TC-0025");
  expect(screen.getByRole("heading", {name: "竖屏图文构图验收"})).toBeInTheDocument();
  expect(screen.getByText(/评分复核 · 制作结果/)).toBeInTheDocument();
  expect(screen.queryByText(/评分复核 · 审查检出/)).toBeNull();
});

it.each(["TC-0027"])("内置定义 %s 可按编号访问", id => {
  mount("/evals/dataset/" + id);
  expect(screen.getByRole("link", {name: "用例永久链接 " + id})).toHaveAttribute("href", "/evals/dataset/" + id);
});

it("主测对象筛选只显示当前类别，不读取样本或运行", () => {
  const request = mockRecords();
  mount("/evals/dataset?subject=package");
  const catalog = within(screen.getByRole("region", { name: "Test Case 案例库" }));
  expect(catalog.getByRole("link", {name: "上传文件与清单不一致"})).toBeInTheDocument();
  expect(catalog.queryByRole("link", {name: ST17_CASE.label})).toBeNull();
  fireEvent.click(catalog.getByRole("link", {name: "图片"}));
  expect(catalog.getByRole("link", {name: ST17_CASE.label})).toBeInTheDocument();
  expect(catalog.queryByRole("link", {name: "上传文件与清单不一致"})).toBeNull();
  expect(request).not.toHaveBeenCalled();
});

it("空景底图只评验证器，四个维度逐档显示数值", async () => {
  const item = EVAL_TEST_CASES.find(c => c.id === "TC-0020")!;
  fixtureRequests(item.folder);
  mount(item.path);
  await screen.findByRole("heading", {name: item.label});
  expect(document.querySelector(".case-focus")).toHaveTextContent("只接受空景。真人和白模都为 0。");
  const rows = within(screen.getByRole("table", {name: "观察与分档"})).getAllByRole("row");
  expect(rows).toHaveLength(5);
  expect(rows[1]).toHaveTextContent("图片类型");
  for (const value of [0,10,20]) expect(rows[1]).toHaveTextContent(value + " 分");
  expect(rows[3]).toHaveTextContent("白模数");
  expect(rows[4]).toHaveTextContent("拦截与放行");
  expect(screen.getByText(/总分 ≥ 100 分/)).toBeVisible();
});

it("公共目录和左栏都不发布下架的案例，旧地址也不会加载样本", async () => {
  const request = mockRecords();
  mount("/evals/dataset/TC-0029");
  await screen.findByRole("region", {name: "Test Case 案例库"});
  expect(screen.getByText("只收跨作品成立的判据。")).toBeVisible();
  const retired = JSON.parse(readFileSync(resolve(process.cwd(), "../../../..",
    "specs/development/ai_video_management/_internal/eval_suite/retired.json"), "utf8"));
  expect(retired["TC-0029"].reason).toContain("悬念");
  for (const id of Object.keys(retired)) {
    expect(document.querySelector('a[href="/evals/dataset/' + id + '"]')).toBeNull();
    expect(CASE_CONTRACTS.some(item => item.id === id || item.defect === retired[id].row.defect)).toBe(false);
  }
  expect(request).not.toHaveBeenCalled();
});

it("每条用例说明跨作品依据和允许的变化", () => {
  mount("/evals/dataset/TC-0027");
  fireEvent.click(screen.getByText("为什么适用于不同作品"));
  expect(screen.getByText(/产品广告剪辑计划、剧情预告剪辑计划/)).toBeVisible();
  expect(screen.getByText(/允许镜头数量和叙事顺序变化/)).toBeVisible();
});

it("人体结构与姿势分类只包含三个可单独访问的图片用例", () => {
  mount("/evals/dataset?subject=image");
  const catalog = within(screen.getByRole("region", {name:"Test Case 案例库"}));
  fireEvent.click(catalog.getByRole("link", {name:"人体结构与姿势"}));
  expect(catalog.getAllByRole("link").filter(link => link.textContent?.includes("TC-"))
    .map(link => link.getAttribute("href"))).toEqual(
    ["/evals/dataset/TC-0003", "/evals/dataset/TC-0004", "/evals/dataset/TC-0005"]);
  expect(catalog.queryByRole("link", {name:FIRST_TEST_CASE.label})).toBeNull();
  fireEvent.click(catalog.getByRole("link", {name:"图片"}));
  expect(catalog.getByRole("link", {name:FIRST_TEST_CASE.label})).toBeVisible();
});

it.each(EVAL_TEST_CASES)("所有用例都有两阶段及七类测量 · $id", async item => {
  if (item.dataset !== "starter") fixtureRequests(item.folder);
  mount(item.path);
  const stage = await screen.findByRole("region", {name:"阶段一 · 测量"});
  const table = within(stage).getByRole("table", {name:"测量项与结果示例"});
  const profiles = JSON.parse(readFileSync(resolve(process.cwd(),"../../../..",
    "specs/development/ai_video_management/_internal/eval_suite/measurements.json"),"utf8"));
  const rows = table.querySelectorAll("tbody tr");
  expect(rows).toHaveLength(Object.values(profiles[item.defect].categories).flat().length);
  for (const tr of rows) {
    expect(tr.children[2].textContent).not.toBe("");
    expect(tr.lastElementChild?.querySelectorAll(".measurement-sample")).toHaveLength(2);
    expect(tr.lastElementChild).toHaveTextContent("FAIL");
    expect(tr.lastElementChild).toHaveTextContent("PASS");
  }
  for (const name of ["结构", "语义", "关系", "证据支持", "覆盖范围", "执行过程", "表达行为"]) {
    expect(stage).toHaveTextContent(name);
  }
  expect(stage).toHaveTextContent("0 项");
  expect(table).not.toHaveTextContent("0 项");
  const assessment = screen.getByRole("region", {name:"阶段二 · 评估"});
  expect(within(assessment).getByRole("table", {name:"观察与分档"})).toBeVisible();
});


it.each(EVAL_TEST_CASES)("$id 的测试要点、正确与错误先于测量和评估", async item => {
  fixtureRequests(item.folder);
  mount(item.path);
  const opening = (await screen.findByRole("region", {name: "测试要点"})).parentElement!;
  const pair = screen.getByRole("region", {name: "正确与错误对照"});
  expect([...opening.children].map(el => el.getAttribute("aria-label"))).toEqual(["测试要点", "正确与错误对照"]);
  const intro = within(opening.firstElementChild as HTMLElement);
  expect(intro.getByRole("heading", { name: "测试目的" })).toBeVisible();
  expect(intro.getByText(item.brief.purpose)).toBeVisible();
  expect(opening.closest("details")).toBeNull();
  expect([...opening.querySelectorAll("dt")].map(el => el.textContent)).toEqual(
    ["具体问题", "测试输入", "测试设置", "样本要求", "检查方法", "通过标准"]);
  const facts = [...opening.querySelectorAll("dd")].map(el => el.textContent);
  expect(facts.slice(0,5)).toEqual([item.brief.question, item.brief.input, item.brief.setup, item.brief.expected, item.brief.observe]);
  if (item.scoring === "pair") expect(facts[5]).toContain("每轮都要拦截错误版、放行正确版");
  else expect(facts[5]).toContain("关键项全部满分");
  if (item.subject === "prompt") expect(item.brief.purpose).toContain("Prompt");
  if (item.subject === "image") expect(item.brief.purpose).toContain("图片");
  if (item.id === "TC-0053") {
    expect(item.brief.input).toContain("两张图片");
    expect(item.brief.setup).toContain("四格都没亮");
    expect(facts[5]).toContain("只验证这组图片");
  }
  expect(within(pair).getAllByRole("heading", {level: 3})[0]).toHaveAccessibleName("正确");
  expect(within(pair).getAllByRole("heading", {level: 3})[1]).toHaveAccessibleName("错误");
  expect(pair).toHaveTextContent(item.brief.correct);
  expect(pair).toHaveTextContent(item.brief.wrong);
  expect(pair.closest("details")).toBeNull();
  const flow = screen.getByRole("region", {name:"本例执行流程"});
  for (const section of [opening.firstElementChild!, pair, flow.nextElementSibling!,
    screen.getByRole("region", {name:"阶段二 · 评估"})]) {
    expect(section.querySelector(".cf-back")).not.toBeNull();
  }
  for (const link of document.querySelectorAll<HTMLAnchorElement>(".cf-back")) {
    expect(document.querySelectorAll(link.hash)).toHaveLength(1);
  }
  const links = flow.querySelectorAll<HTMLAnchorElement>(".cf-items li > a");
  expect(links.length).toBe(caseDiagram(item).elements.length);
  for (const link of links) {
    const matches = document.querySelectorAll<HTMLAnchorElement>(link.hash);
    expect(matches, item.id + " " + link.textContent).toHaveLength(1);
    expect(matches[0].hash).toBe("#" + link.closest("li")!.id);
    expect(matches[0]).toHaveTextContent("要素 " + link.hash.split("-").at(-1));
  }
  expect(opening.nextElementSibling).toBe(flow);
  expect(flow.nextElementSibling).toHaveAttribute("aria-label", "阶段一 · 测量");
  expect(screen.getByRole("region", {name: "阶段二 · 评估"})).toBeVisible();
});

it("流程图逐步说明执行环境、输入输出和隔离，区分诊断与隔离盲测", () => {
  mount("/evals/flow");
  const diagram = screen.getByRole("figure", {name:"从用例准入到评估的执行路径"});
  const steps = diagram.querySelectorAll(".flow-step");
  expect(steps).toHaveLength(8);
  for (const step of steps) {
    expect(step.querySelector(".flow-env")).not.toBeEmptyDOMElement();
    expect([...step.querySelectorAll("dt")].map(el => el.textContent)).toEqual(["输入","输出","隔离"]);
    expect(step.querySelectorAll("dd")).toHaveLength(3);
  }
  expect(screen.getByRole("region", {name:"正式盲测路径"})).toHaveTextContent("无工具、外网或共享历史");
  expect(screen.getByRole("region", {name:"本地诊断路径"})).toHaveTextContent("不提供安全沙箱");
  const example = screen.getByRole("region", {name:"TC-0006 输入输出示例"});
  const packet = JSON.parse(example.querySelector("pre")!.textContent!);
  expect(Object.keys(packet)).toEqual(["permissions","submitted"]);
  expect(packet.submitted).toEqual([[1,"identity"],[2,"identity"]]);
  expect(example).toHaveTextContent("仅证明这次脚本诊断通过");
});

it("在架用例各自绑定流程，匿名预检、脚本和参考标注不能混用", () => {
  const path = resolve(process.cwd(), "../../../..", "specs/development/ai_video_management/_internal/eval_suite");
  const pins = JSON.parse(readFileSync(resolve(path, "blind_inputs.json"),"utf8"));
  const catalog = JSON.parse(readFileSync(resolve(path, "admission.json"),"utf8"));
  expect(Object.keys(FLOW_SOURCES).sort()).toEqual(CASE_CONTRACTS.map(row => row.id).sort());
  for (const row of CASE_CONTRACTS) {
    const {elements, displayOnly, steps, preview, isolated} = caseDiagram(row);
    const source = FLOW_SOURCES[row.id as keyof typeof FLOW_SOURCES];
    const seal = catalog.cases.find((item: {defect: string}) => item.defect === row.defect).seal;
    expect(Boolean(preview), row.id).toBe(pins[row.id]?.seal === seal);
    if (preview) {
      expect(preview.input.map(i => i.title)).toEqual(source.inputs.map(([label]) => label));
      expect(preview.input.some(i => source.local?.some(([title]) => i.title === title))).toBe(false);
      expect(steps.flatMap(step => step.input)).not.toContain(preview.output);
    }
    if (isolated.length) {
      expect(isolated[0].input).toEqual([preview!.output]);
      expect(isolated[1].input[0]).toBe(isolated[0].output);
      expect(isolated[2].input[0]).toBe(isolated[1].output);
      expect(isolated[3].input[0]).toBe(isolated[2].output);
      expect(isolated.flatMap(s => s.input)).not.toContain(steps[0].output);
    }
    const all = [...steps, ...isolated, ...(preview ? [preview] : [])];
    expect(elements.map(i => i.id)).toEqual(elements.map((_,i) => i+1));
    expect(elements.every(i => i.title.trim() && i.text.trim())).toBe(true);
    const referenced = new Set(all.flatMap(step => [...step.input, step.output]));
    expect(elements.filter(item => !referenced.has(item))).toEqual(displayOnly);
    expect(displayOnly.every(item => item.text.includes("仅供对照"))).toBe(true);
    for (const step of all) {
      expect(step.input.length).toBeGreaterThan(0);
      expect(step.input.every(i => i.id < step.output.id)).toBe(true);
    }
    for (let i = 1; i < steps.length; i++) expect(steps[i].input).toContain(steps[i-1].output);
    expect(steps[1].input.map(i => i.title)).not.toContain("评分依据");
    expect(steps[2].input.map(i => i.title)).toContain("评分依据");
  }
});

it("TC-0008 的流程按两侧输入分别说明数量和指纹范围", () => {
  const row = CASE_CONTRACTS.find(row => row.id === "TC-0008")!;
  const flow = caseDiagram(row);
  for (const [side, label] of [["after", "正例"], ["before", "反例"]]) {
    const folder = resolve(process.cwd(), "../../../..", row.folder, side);
    const {refs} = JSON.parse(readFileSync(resolve(folder, "input.json"), "utf8"));
    expect(flow.elements.find(i => i.title === "参考清单")?.text).toContain(label + " " + refs.length + " 份");
    const paths = new Set(["manifest.json", "prompt.txt", ...refs.flatMap((r: {file:string; upload:string}) => [r.file, r.upload])]);
    const files = JSON.parse(readFileSync(resolve(folder, "../manifest.json"), "utf8"));
    const actual = Object.keys(files).filter(p => p.startsWith(side + "/pack/")).length;
    expect(flow.elements.find(i => i.title === "目录实况")?.text).toMatch(
      new RegExp(label + "登记 " + paths.size + " 个(?:文件)?、实有 " + actual + " 个"));
  }
  expect(flow.steps[0].output.text).toContain("上传副本只核对路径");
});

it("TC-0006 的编号可双向定位，不触发新的读取", async () => {
  const row = CASE_CONTRACTS.find(row => row.id === "TC-0006")!;
  const requests = fixtureRequests(row.folder);
  mount(row.path);
  const flow = await screen.findByRole("region",{name:"本例执行流程"});
  const reads = requestedFiles(requests);
  const buttons = within(flow).getAllByRole("button", {name:"7 两轮记录"});
  expect(buttons).toHaveLength(3);
  fireEvent.click(buttons[0]);
  expect(buttons.every(b => b.getAttribute("aria-pressed")==="true")).toBe(true);
  expect(flow.querySelectorAll(".cf-steps li.is-related")).toHaveLength(2);
  expect(within(flow).getByRole("status")).toHaveTextContent("第1轮");
  fireEvent.click(buttons[1]);
  expect(flow.querySelectorAll(".is-related")).toHaveLength(0);
  expect(requestedFiles(requests)).toEqual(reads);
});

it("隔离盲测只读取本例展示副本，不将预检和旧脚本分数当作盲测结果", async () => {
  const spy = vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response("missing", {status:404}));
  mount("/evals/isolated/TC-0006");
  expect(await screen.findByText("本机没有可读取的当前版本结果。")).toBeVisible();
  expect(screen.getByText(/isolated_run --case TC-0006/)).toBeVisible();
  expect(screen.queryByRole("region", {name:"隔离执行结果"})).toBeNull();
  expect(spy).toHaveBeenCalledTimes(1);
  expect(spy.mock.calls[0][1]?.method).toBe("GET");
});
