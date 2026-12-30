import { test, expect } from "@playwright/test";
import { EVAL_MODULES, FIRST_TEST_CASE, MATERIAL_LABELS_CASE } from "../src/lib/evalSuite";

test("测试要点先于对照，正确和错误在宽屏并排、窄屏上下排列", async ({page}) => {
  await page.setViewportSize({width: 1440, height: 900});
  await page.goto("/evals/dataset/TC-0006");
  const brief = page.getByRole("region", {name: "测试要点"});
  const pair = page.getByRole("region", {name: "正确与错误对照"});
  await expect(brief).toBeVisible();
  await expect(pair).toBeVisible();
  expect((await brief.boundingBox())!.y).toBeLessThan((await pair.boundingBox())!.y);
  const photos = pair.getByRole("img");
  await expect(photos).toHaveCount(4);
  await photos.evaluateAll(nodes => Promise.all(nodes.map(n => (n as HTMLImageElement).decode())));
  for (const [i, side] of ["after", "before"].entries()) {
    const group = pair.locator(".case-usage").nth(i);
    await expect(group.getByText("原始提示词", {exact: true})).toBeVisible();
    await expect(group.locator("pre")).toHaveText(i ? "图片一用于人物外貌，图片二也用于人物外貌。" : "图片一用于人物外貌，图片二仅表示二人相对位置。");
    await expect(group.locator("pre")).toBeVisible();
    const portrait = group.getByRole("img", {name: /^图一/});
    const layout = group.getByRole("img", {name: /^图二/});
    await expect(portrait).toBeVisible();
    await expect(layout).toBeVisible();
    await expect(portrait).toHaveAttribute("src", new RegExp(side + "%2Fpack%2Fportrait[.]jpg(?:&|$)"));
    await expect(layout).toHaveAttribute("src", new RegExp(side + "%2Fpack%2Fsecond[.]png(?:&|$)"));
    await expect(group.locator("figure").last().locator("strong")).toContainText(i ? "人物外貌" : "两人站位");
  }
  const positions = () => pair.locator("h3").evaluateAll(headings =>
    headings.map(h => ({x: h.getBoundingClientRect().left, y: h.getBoundingClientRect().top})));
  const [left, right] = await positions();
  expect(left.x).toBeLessThan(right.x);
  expect(left.y).toBe(right.y);
  await page.setViewportSize({width: 390, height: 850});
  for (const img of await photos.all()) {
    await expect(img).toBeVisible();
    expect(await img.evaluate(el => el.getBoundingClientRect().right)).toBeLessThanOrEqual(390);
  }
  const [top, bottom] = await positions();
  expect(top.y).toBeLessThan(bottom.y);
  expect(top.x).toBe(bottom.x);
  expect(await pair.evaluate(el => el.getBoundingClientRect().right)).toBeLessThanOrEqual(390);
});

test("案例定义独立于执行记录，Runner按日期选择真实运行并查看报告，全程只读", async ({ page }) => {
  const writes: string[] = [];
  const evalReads: string[] = [];
  page.on("request", request => {
    if (request.method() !== "GET" && request.method() !== "HEAD") writes.push(request.url());
    if (request.url().includes("/api/evals")) evalReads.push(request.url());
  });
  await page.goto("/evals/dataset?run=ignored");
  const nav = page.getByRole("navigation", { name: "Eval Suite 导航" });
  const main = page.getByRole("main");
  for (const module of EVAL_MODULES) await expect(nav.getByRole("link", { name: module.label, exact: true })).toBeVisible();
  await expect(nav.getByRole("link", { name: "Target", exact: true })).toHaveCount(0);
  await expect(nav.getByRole("link", { name: "Grader", exact: true })).toHaveCount(0);
  await expect(main.getByRole("region", { name: "Test Case 案例库" })).toBeVisible();
  await expect(main.getByText(/执行记录：|评分历史|输入指纹/)).toHaveCount(0);
  await page.screenshot({ path: test.info().outputPath("test-case-catalog.png"), fullPage: true });
  await nav.getByRole("link", { name: FIRST_TEST_CASE.label }).click();
  await expect(main.getByRole("heading", { name: "错误", exact: true })).toBeVisible();
  await expect(main.getByRole("heading", { name: "正确", exact: true })).toBeVisible();
  await expect(main.getByRole("heading", { name: "Expectation · 期望行为" })).toBeVisible();
  for (const image of await main.getByRole("img").all()) {
    await expect(image).toBeVisible();
    await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth > 0)).toBe(true);
  }
  const panels = main.locator(".test-case-comparison > section");
  const wrong = await panels.nth(1).boundingBox();
  const correct = await panels.nth(0).boundingBox();
  expect(wrong && correct && Math.abs(wrong.y - correct.y) < 2 && correct.x < wrong.x).toBeTruthy();
  await expect(main.getByText(/执行记录：|评分历史|输入指纹/)).toHaveCount(0);
  await expect(main.locator('form, input, select, button:not(.case-flow button[type="button"])')).toHaveCount(0);
  expect(evalReads).toEqual([]);
  await page.screenshot({ path: test.info().outputPath("test-case-comparison.png"), fullPage: true });

  await nav.getByRole("link", { name: MATERIAL_LABELS_CASE.label }).click();
  await expect(main.getByRole("region", { name: "Test Case 定义" })).toBeVisible();
  await expect(main.getByText(/只能放在片头或片尾专门提醒观众的独立页面/)).toBeVisible();
  await main.getByText(/样本背景与输入/).click();
  await expect(main.getByText(/即使这句话出现在开头，也属于正文叠字/)).toBeVisible();
  await expect(main.getByText(/本片未观察到“AI生成图”/)).toBeVisible();
  for (const image of await main.locator(".test-case-comparison img").all()) await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth === 1080)).toBe(true);
  await page.screenshot({ path: test.info().outputPath("material-label-case.png"), fullPage: true });
  await main.getByText("其他时间点的负例", { exact: true }).click();
  const extra = main.locator(".eval-label-examples img");
  for (const image of await extra.all()) {
    await image.scrollIntoViewIfNeeded();
    await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth === 1080)).toBe(true);
  }
  await main.getByText("原始案例视频与来源", { exact: true }).click();
  const video = main.locator("video");
  await video.evaluate((node: HTMLVideoElement) => node.load());
  await expect.poll(() => video.evaluate((node: HTMLVideoElement) => node.readyState >= 1)).toBe(true);
  expect(await video.evaluate((node: HTMLVideoElement) => node.duration)).toBeCloseTo(34, 0);
  expect(evalReads).toEqual([]);

  const list = page.waitForResponse(response => response.url().endsWith("/api/evals"));
  await nav.getByRole("link", { name: "Runner", exact: true }).click();
  const { runs } = await (await list).json();
  await expect(main.getByRole("region", { name: "运行详情" })).toHaveCount(0);
  const tree = nav.getByRole("list", { name: "按日期排列的运行" });
  await expect(tree.getByRole("link")).toHaveCount(runs.length);
  expect(evalReads.filter(url => url.includes("/runs/"))).toEqual([]);
  const runId = "7ed83b59850e494190a05a7ff365e63f";
  const runLink = tree.locator(`a[href="/evals/runner/${runId}"]`);
  const folder = tree.locator("details").filter({ has: page.locator(`a[href="/evals/runner/${runId}"]`) });
  await folder.locator("summary").click();
  await expect(runLink).not.toBeVisible();
  await folder.locator("summary").click();
  await runLink.click();
  await expect(runLink).toHaveAttribute("aria-current", "page");
  await expect(main.getByRole("region", { name: "运行详情" })).toBeVisible();
  const verdict = main.getByRole("region", { name: "评测结论" });
  await expect(verdict.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  await expect(verdict.getByText(/0 条观察标有 V01/)).toBeVisible();
  await expect(verdict.getByText(/25.06%/)).toBeVisible();
  const verdictBox = await verdict.boundingBox();
  expect(verdictBox && verdictBox.y < 160).toBeTruthy();
  await expect(main.getByRole("heading", { name: "Target · 本次被测配置" })).not.toBeVisible();
  await expect(main.getByRole("heading", { name: "Observations · 实际观察（3）" })).toBeVisible();
  await expect(main.getByRole("heading", { name: "Measurements · 测量（10）" })).toBeVisible();
  await page.screenshot({ path: test.info().outputPath("runner-record.png"), fullPage: true });
  await main.getByRole("heading", { name: "Measurements · 测量（10）" }).scrollIntoViewIfNeeded();
  await page.screenshot({ path: test.info().outputPath("runner-measurements.png"), fullPage: true });
  await main.getByText("运行配置与原始记录", { exact: true }).click();
  await expect(main.getByRole("heading", { name: "Target · 本次被测配置" })).toBeVisible();
  await main.getByRole("link", { name: "查看本次报告" }).click();
  await expect(page).toHaveURL(new RegExp(`/evals/report\\?run=${runId}$`));
  await expect(main.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  await expect(main.getByText(/原规则历史结果：通过/)).toBeVisible();
  await expect(main.getByRole("link", { name: "查看 observation 和 measurement" })).toHaveAttribute("href", `/evals/runner/${runId}`);
  await page.screenshot({ path: test.info().outputPath("test-case-eval-result.png"), fullPage: true });
  await page.reload();
  await expect(main.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  expect(writes).toEqual([]);
});

test("素材提示eval分离历史失败和自动判定、6个违规镜头、观察测量及正确案例链接", async ({ page }) => {
  const list = await (await page.request.get("/api/evals")).json();
  await page.goto("/evals/report");
  const main = page.getByRole("main");
  await expect(main.getByRole("link", { name: "查看 observation 和 measurement" })).toHaveAttribute("href", `/evals/runner/${list.runs[0].id}`);
  await page.goto("/evals/report?run=50403589363948af89422893036abb18");
  await expect(main.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  await expect(main.getByText(/原规则历史结果：未通过/)).toBeVisible();
  await expect(main.getByRole("link", { name: "查看案例评分标准" })).toHaveAttribute("href", MATERIAL_LABELS_CASE.path);
  await expect(main.getByText(/报告标记 6 镜头/)).toBeVisible();
  await main.getByRole("link", { name: "查看 observation 和 measurement" }).click();
  await expect(page).toHaveURL(/\/evals\/runner\/50403589363948af89422893036abb18$/);
  await expect(main.getByRole("heading", { name: "Observations · 实际观察（6）" })).toBeVisible();
  await expect(main.getByRole("heading", { name: "Measurements · 测量（11）" })).toBeVisible();
  await expect(main.getByText("真实发掘照片 · 原图已有彩色标记", { exact: true })).toBeVisible();
  await expect(main.getByText("真实拼合图 · 论文面板 b", { exact: true })).toBeVisible();
  await expect(main.getByRole("link", { name: "查看 Test Case 与 Expectation" })).toHaveAttribute("href", MATERIAL_LABELS_CASE.path);
  await page.screenshot({ path: test.info().outputPath("material-label-eval-verdict.png"), fullPage: true });
  await page.reload();
  await expect(main.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
});

test("制作记录不套用审查模板，旧通过不构成自动放行", async ({ page }) => {
  await page.goto("/evals/report?run=5d9a8359a8c849b485c41dd841c3f606");
  const main = page.getByRole("main");
  const verdict = main.getByRole("region", { name: "评测结论" });
  await expect(verdict.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  await expect(verdict).toContainText("整轮自动判定 · 制作");
  await expect(verdict).not.toContainText("V01");
  await expect(main.getByText(/原规则历史结果：通过/)).toBeVisible();
  await expect(main.getByText(/缺陷必须定位到V01|本次是对已有审查输出的重评/)).toHaveCount(0);
});

test("ST17 重评分列与冻结依据", async ({ page }) => {
  await page.goto("/evals/report?run=5f69334ccf794d7f944355a300181499");
  const rubric = page.getByRole("region", { name: "多维评分" });
  await expect(rubric.getByText("60 / 100 · 部分命中")).toBeVisible();
  await expect(rubric.getByText("关键项未达标 · 握持方向、因果推理")).toBeVisible();
  await expect(rubric.locator("blockquote")).toHaveCount(7);
  await expect(page.getByRole("heading", { name: "INCONCLUSIVE · 无法判定" })).toBeVisible();
  await page.getByRole("link", { name: "查看案例评分标准" }).click();
  await expect(page).toHaveURL(/TC-0003$/);
  await expect(page.getByRole("heading", { name: "Rubric · 评分标准" })).toBeVisible();
  await expect(page.getByText(/评分复核 · 审查检出 · v4/)).toBeVisible();
  await expect(page.getByText("关键项", { exact: true })).toHaveCount(4);
});

test("只按编号定位，别名和下架编号不能加载用例", async ({ page }) => {
  test.setTimeout(240_000);
  const routeExpect = expect.configure({timeout: 90_000});
  const main = page.getByRole("main");
  await page.goto("/evals/dataset/TC-0004");
  await routeExpect(page).toHaveURL(/TC-0004$/);
  await routeExpect(main.getByRole("link", {name: "用例永久链接 TC-0004"})).toHaveAttribute("href", "/evals/dataset/TC-0004");
  await routeExpect(main.locator(".case-identity")).toContainText("图片");
  await routeExpect(main.locator(".case-prompt")).toHaveCount(0);
  for (const slug of ["st2", "resting-arm", "TC-0009", "TC-0029", "attacker-reveal", "TC-0026"]) {
    await page.goto("/evals/dataset/" + slug);
    await routeExpect(page).toHaveURL(/\/evals\/dataset$/);
    await routeExpect(main.locator(".case-identity")).toHaveCount(0);
    await routeExpect(page.locator('.test-case-nav a[href$="/' + slug + '"]')).toHaveCount(0);
  }
  await page.goto("/evals/dataset/TC-0025");
  await routeExpect(main.getByRole("heading", {name: "竖屏图文构图验收"})).toBeVisible();
  await routeExpect(main.getByText(/评分复核 · 审查检出/)).toHaveCount(0);
});

test("用例只展示分档，运行报告单独显示验证器分数", async ({page}) => {
  const main = page.getByRole("main");
  await page.goto("/evals/dataset/TC-0020");
  await expect(main.locator(".case-focus")).toContainText("只接受空景。真人和白模都为 0。");
  await expect(main.getByRole("table", {name: "观察与分档"}).getByRole("row")).toHaveCount(5);
  await expect(main.getByRole("table", {name: "验证器逐项得分"})).toHaveCount(0);
  await page.screenshot({ path: test.info().outputPath("count-case.png") });
  const response = await page.request.get("/api/evals");
  const {runs} = await response.json();
  const run = runs.find((r: {name: string}) => r.name === "TC-0019 · 道具守恒盲测");
  expect(run).toBeTruthy();
  await page.goto("/evals/report?run=" + run.id);
  await expect(main.getByRole("table", {name: "验证器逐项得分"})).toContainText("负例拦截，正例放行");
  await expect(main.getByRole("heading", {name:"PASS · 100 / 100"})).toBeVisible();
});

test("人物故事板按格核对，参考标注和两轮盲审结果分开显示", async ({page}) => {
  const main = page.getByRole("main");
  await page.goto("/evals/dataset/TC-0021");
  await expect(page).toHaveURL(/\/evals\/dataset$/);
  await expect(main.getByText("故事板逐格人数")).toHaveCount(0);
  const {runs} = await (await page.request.get("/api/evals")).json();
  const run = runs.find((r: {name: string}) => r.name === "TC-0021 · 故事板逐格人数");
  expect(run).toBeTruthy();
  await page.goto("/evals/report?run=" + run.id);
  await expect(main.getByRole("table", {name:"验证器逐项得分"})).toContainText("6 项吻合，共 6 项");
  await expect(main.getByRole("heading", {name:"PASS · 100 / 100"})).toBeVisible();
  await expect(main.getByRole("heading", {name:"负例 · 拦截"})).toBeVisible();
  await expect(main.getByRole("heading", {name:"正例 · 放行"})).toBeVisible();
  await expect(main.getByText(/第 1 格 · 写实人物图 · 真人 2 · 白模 0/)).toBeVisible();
});

test("从右臂用例返回人体结构与姿势，三个检出目标分别计分", async ({page}) => {
  const main = page.getByRole("main");
  await page.goto("/evals/dataset/TC-0004");
  await expect(main.locator(".case-focus")).toContainText("右手可以被遮住");
  await expect(main.locator(".case-focus")).toContainText("贴床的右臂");
  await expect(main.getByRole("table", {name: "观察与分档"})).toContainText("遮挡可信度");
  const pair = main.getByRole("region", {name: "正确与错误对照"});
  const images = pair.locator("img");
  await expect(images).toHaveCount(2);
  await expect(images.first()).toHaveAttribute("src", /%2FA.png/);
  await expect(images.last()).toHaveAttribute("src", /%2FB.png/);
  await images.evaluateAll(nodes => Promise.all(nodes.map(img => (img as HTMLImageElement).decode())));
  await expect(pair.getByRole("heading", {name:"正确", exact:true})).toBeVisible();
  await expect(pair.getByRole("heading", {name:"错误", exact:true})).toBeVisible();
  await pair.screenshot({path: test.info().outputPath("arm-pair.png")});
  await page.screenshot({path: test.info().outputPath("anatomy.png")});
  await main.getByRole("link", {name:"人体结构与姿势"}).click();
  await expect(page).toHaveURL(/subject=image&category=anatomy/);
  await expect(main.locator(".test-case-finding")).toHaveCount(3);
  await main.locator(".test-case-finding a").filter({hasText:"TC-0005"}).click();
  await expect(main.getByRole("table", {name:"观察与分档"})).toContainText("接触与受力");
  await expect(main.locator(".case-focus")).not.toContainText("右臂");
});

test("七类固定，测量记录与策略复算分开", async ({page}) => {
  await page.goto("/evals/dataset/TC-0004");
  const stage = page.getByRole("region", {name:"阶段一 · 测量"});
  const table = stage.getByRole("table", {name:"测量项与结果示例"});
  await expect(table.locator("tbody tr")).toHaveCount(10);
  const sample = table.getByRole("row", {name:/对这侧肢体的描述/}).locator("td:last-child");
  await expect(sample).toContainText("FAIL仅手不可见");
  await expect(sample).toContainText("PASS整臂像消失或截断");
  await expect(table).not.toContainText("衣料");
  await table.screenshot({path: test.info().outputPath("measurement-table.png")});
  await stage.getByRole("link", {name:/转到阶段二/}).click();
  await expect(page.getByRole("heading", {name:"阶段二 · 评估"})).toBeInViewport();
  await page.goto("/evals/report?run=5f69334ccf794d7f944355a300181499");
  const replay = page.getByRole("region", {name:"原子测量与评估"});
  await expect(replay).toContainText("FAIL · 70 / 100");
  await expect(replay).toContainText("握持方向");
  await expect(replay).toContainText("未提及");
  await expect(page.getByRole("region", {name:"多维评分"})).toContainText("60 / 100");
});

test("侧卧双图报告显示本次判断，历史单图不计入正例", async ({page}) => {
  await page.goto("/evals/report?run=9ca519054bd94143b971d3eb15eeca54");
  const verdict = page.getByRole("region", {name:"评测结论"});
  await expect(verdict).toContainText("PASS · 100 / 100");
  await expect(verdict).toContainText("图 B（错误） · 补证再审");
  await expect(verdict).toContainText("图 A（正确） · 放行");
  await expect(page.getByRole("note").filter({hasText: "隔离核验"})).toContainText("未验证");
  const replay = page.getByRole("region", {name:"原子测量与评估"});
  await expect(replay.getByRole("table").locator("tbody tr")).toHaveCount(10);
  await page.goto("/evals/report?run=af9fe234d8d74ceea9998c81620e1f90");
  await expect(replay).toContainText("旧版仅评图 B");
  await expect(replay.getByRole("table").locator("tbody tr")).toHaveCount(8);
});

test("评审页区分被测输入和评分端文件", async ({page}) => {
  await page.goto("/eval-review/index.html#blind");
  await expect(page.locator("#blind")).toHaveText("盲测隔离");
  const wire = await (await page.request.get("/eval-review/blind_input.schema.json")).json();
  expect(wire.oneOf.every((v: {additionalProperties:boolean}) => !v.additionalProperties)).toBe(true);
  const example = await (await page.request.get("/eval-review/TC-0004.json")).json();
  expect(example.hidden_answer_key).toBe("grader_only");
  expect(example.blind_input.tools).toEqual([]);
});

test("用例与 Runner 可直达流程图，手机能读完整流程且不派发任务", async ({page}) => {
  const writes: string[] = [];
  page.on("request", req => {if (req.method() === "POST") writes.push(req.url());});
  const main = page.getByRole("main");
  for (const from of ["/evals/dataset/TC-0006","/evals/runner"]) {
    await page.goto(from);
    if (from.includes("/dataset/")) {
      await main.getByRole("link", {name:"本例流程图"}).click();
      await expect(page).toHaveURL(/TC-0006#case-flow$/);
      const flow = main.getByRole("region", {name:"本例执行流程"});
      await expect(flow).toBeInViewport();
      await flow.getByRole("button", {name:"6 匿名输入"}).first().click();
      await expect(flow.getByRole("status")).toContainText("permissions + submitted");
      await expect(flow.locator(".cf-preview .is-related")).toHaveCount(2);
      await main.getByRole("link", {name:"查看全套流程与隔离说明"}).click();
    } else {
      await main.getByRole("link", {name:"测试执行流程图"}).click();
    }
    await expect(page).toHaveURL(/\/evals\/flow$/);
    await expect(main.getByText("隔离盲测已按用例启用")).toBeVisible();
  }
  await page.setViewportSize({width:390,height:850});
  await page.reload();
  await expect(main.locator(".flow-step")).toHaveCount(8);
  await main.getByText("阶段二 · 裁决与报告").scrollIntoViewIfNeeded();
  await expect(main.locator(".flow-example pre")).toContainText("submitted");
  expect(await main.locator(".eval-flow").evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true);
  await main.getByRole("link", {name:"查看用例与图片"}).click();
  await expect(page).toHaveURL(/TC-0006$/);
  expect(writes).toEqual([]);
});

test("要素链接展开证据，返回原编号，跨用例可直接访问分档", async ({page}) => {
  await page.goto("/evals/dataset/TC-0006#case-flow");
  const entry = page.getByRole("link", {name:"查看要素 3 · 审片分镜"});
  await entry.click();
  const ref = page.getByRole("link", {name:"返回要素 3 · 审片分镜"});
  await expect(ref).toBeInViewport();
  await expect(ref).toBeFocused();
  await expect(page.getByText(/许可清单有三项/)).toBeVisible();
  await ref.click();
  await expect(entry).toBeInViewport();
  await expect(page.locator("#case-item-3")).toBeFocused();
  await page.setViewportSize({width:390,height:800});
  await page.goto("/evals/dataset/TC-0023#case-flow");
  await page.getByRole("link", {name:/查看要素 .* · 分档与权重/}).click();
  const weights = page.getByRole("link", {name:/返回要素 .* · 分档与权重/});
  await expect(weights).toBeInViewport();
  await page.reload();
  await expect(weights).toBeInViewport();
  await weights.click();
  await expect(page.getByRole("link", {name:/查看要素 .* · 分档与权重/})).toBeInViewport();
});
