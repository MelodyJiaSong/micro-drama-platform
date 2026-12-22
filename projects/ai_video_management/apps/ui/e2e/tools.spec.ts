import { expect, test } from "@playwright/test";

test.use({ channel: process.env.PLAYWRIGHT_CHANNEL });

const submitId = "12345678-1234-1234-1234-123456789012";
const catalog = {
  tools: [{
    tool_id: "tools.jimeng", name: "即梦七种创作入口", path: "tools/jimeng.py", category: "即梦与生成服务",
    summary: "即梦七种创作入口", details: "prepare 离线；submit 单次执行；query 查询和下载。",
    when_to_use: "需要构造或查询生成任务时使用", cost: "视频首轮 60 积分，以回执为准",
    usage: "python tools/jimeng.py --help", example: "python tools/jimeng.py modes", runnable: true,
    actions: ["modes", "prepare", "submit", "query"], support: "七类基础功能已实测", support_note: "未知结果只查原 ID。",
  }],
  categories: ["即梦与生成服务"], total: 1,
  authorization_phrase: "我确认本次提交可能消耗即梦积分，并已审阅请求参数。", login_required: false, login_hint: "请配置会话",
  session_state: "cached", session_server_verified: false, image_available: true,
};

test("工具台完成文档浏览、离线构造、确认提交与原任务查询", async ({ page }) => {
  const errors: string[] = [];
  const calls: { path: string; body: Record<string, unknown> | null }[] = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.route("**/api/tree?*", route => route.fulfill({ json: { type: "section", name: "root", path: "", children: [] } }));
  await page.route("**/api/global-workflow", route => route.fulfill({ json: { sources: [], groups: [], categories: [] } }));
  await page.route("**/api/tools**", async route => {
    const url = new URL(route.request().url());
    const body = route.request().postDataJSON() as Record<string, unknown> | null;
    if (url.pathname !== "/api/tools") calls.push({ path: url.pathname, body });
    if (url.pathname === "/api/tools") return route.fulfill({ json: catalog });
    if (url.pathname === "/api/tools/run") return route.fulfill({ json: {
      tool_id: "tools.jimeng", action: "modes", exit_code: 0, stdout: "", stderr: "", duration_ms: 1,
      result: { modes: [{ mode: "video", model_key: "seedance", status: "live_completed", scope: "默认组合已实测", parameters: ["text"] }], known_gaps: [] },
    } });
    const operation = url.pathname.endsWith("/prepare") ? "prepare" : url.pathname.endsWith("/submit") ? "submit" : "query";
    return route.fulfill({ json: {
      operation, mode: "video", submit_id: submitId, sent: operation !== "prepare",
      result: operation === "query" ? { complete: true, status: 50 } : { submit_id: submitId },
      target: ".audit/service_requests/ui_tool_tests/task/result.json", next_action: "只查询原任务", warnings: [],
    } });
  });
  await page.goto("/tools?tool=tools.jimeng&mode=video");
  await expect(page.getByRole("heading", { name: "创作工作台" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "创作类型" })).toBeVisible();
  await expect(page.getByText("Cost / 成本")).toHaveCount(0);
  await expect(page.getByRole("tree", { name: "通用工具" })).toHaveCount(0);
  await page.getByRole("button", { name: "预览生成参数" }).click();
  await expect(page.getByText("已构造，尚未发送")).toBeVisible();
  const submit = page.getByRole("button", { name: "确认并提交一次（可能扣积分）" });
  await expect(submit).toBeDisabled();
  await page.getByRole("checkbox", { name: /我确认本次提交/ }).check();
  await expect(submit).toBeEnabled();
  await submit.click();
  await expect(page.getByText("提交回执")).toBeVisible();
  await page.getByRole("button", { name: "查询同一任务" }).click();
  await expect(page.getByText("原任务查询结果")).toBeVisible();
  expect(calls.find(call => call.path === "/api/tools/jimeng/prepare")?.body).toMatchObject({ mode: "video", options: { duration_s: 5 } });
  expect(calls.find(call => call.path === "/api/tools/jimeng/query")?.body).toMatchObject({ submit_id: submitId });
  await page.getByRole("heading", { name: "创作工作台" }).scrollIntoViewIfNeeded();
  await page.screenshot({ path: "../../../../.audit/creation-workspace-desktop.png", fullPage: true });
  await page.getByRole("button", { name: "生成图片", exact: true }).first().click();
  await expect(page.getByLabel("画面提示词")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: "../../../../.audit/creation-workspace-mobile.png", fullPage: true });
  expect(errors).toEqual([]);
});
