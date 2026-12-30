import { expect as browserExpect, test } from "@playwright/test";

const expect = browserExpect.configure({ timeout: 90_000 });
test.setTimeout(240_000);
const modules = ["story", "filming", "prompts", "edit", "sound", "delivery"];

test("workflow shows six modules and independent support", async ({ page }) => {
  await page.goto("/workflow");
  await expect(page.getByRole("heading", { name: "全局工作流", exact: true })).toBeVisible();
  await expect(page.locator('.global-workflow a[href="/workflow/category/ai-video"]')).toBeVisible();
  await expect(page.getByText("独立支持：Research · 人物、场景与物件资产")).toBeVisible();
  await expect(page.getByText("六阶段", { exact: false })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "打开工具", exact: true })).toHaveCount(0);
  await expect(page.getByText("公共音乐库", { exact: true })).toHaveCount(0);
  await expect(page.locator('[data-path="ai_videos/_bgm"]')).toHaveCount(0);
});

test("global workflow is an expandable navigation tree with nested knowledge", async ({ page }, testInfo) => {
  await page.goto("/");
  const root = page.locator('.tree-item[data-path="/workflow"]');
  await expect(root).toHaveAttribute("aria-level", "1");
  await expect(root).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByRole("button", { name: "查看 AI 短剧端到端工作流" })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "查看影视改编全局知识" })).toHaveCount(0);
  await root.click();
  await expect(root).toHaveAttribute("aria-expanded", "true");
  const category = page.locator('.tree-item[data-path="/workflow/category/ai-video"]');
  await expect(category).toHaveAttribute("aria-level", "2");
  await category.click();
  for (const module of modules) {
    await expect(page.locator(`.tree-item[data-path="/workflow/${module}"]`)).toHaveAttribute("aria-level", "3");
  }
  const filming = page.locator('.tree-item[data-path="/workflow/filming"]');
  await filming.getByRole("button", { name: "Expand", exact: true }).click();
  const knowledge = page.locator('.tree-item[data-path="/workflow/source/repo%3A.agents%2Fskills%2Fai-videos-pipeline%2Fmodules%2Ffilming-shots.md"]');
  await expect(knowledge).toHaveAttribute("aria-level", "4");
  await knowledge.click();
  await expect(page).toHaveURL(/filming-shots\.md$/);
  await expect(knowledge).toHaveAttribute("aria-selected", "true");
  await expect(page.getByRole("heading", { name: /镜头（shot）/, level: 1 })).toBeVisible();
  await testInfo.attach("workflow-navigation", { body: await page.screenshot(), contentType: "image/png" });
  await page.reload();
  await expect(knowledge).toBeVisible();
  await expect(knowledge).toHaveAttribute("aria-selected", "true");
  await filming.click();
  await expect(filming).toHaveAttribute("aria-expanded", "true");
  await filming.getByRole("button", { name: "Collapse", exact: true }).click();
  await expect(knowledge).toHaveCount(0);
  const story = page.locator('.tree-item[data-path="/workflow/story"]');
  await story.focus();
  await story.press("Enter");
  await expect(page).toHaveURL(/\/workflow\/story$/);
  await expect(story).toHaveAttribute("aria-selected", "true");
  await expect(page.getByLabel("故事创作", { exact: true })).toBeEmpty();
  await page.locator('.tree-item[data-path="/workflow/prompts"]').click();
  await expect(page.getByRole("heading", { name: /Prompt 编译与出片/, level: 1 })).toBeVisible();
  await page.getByRole("button", { name: "折叠全部", exact: true }).click();
  await expect(root).toHaveAttribute("aria-expanded", "false");
  await expect(story).toHaveCount(0);
  await root.focus();
  await root.press("ArrowRight");
  if (await category.getAttribute("aria-expanded") !== "true") await category.click();
  await expect(story).toBeVisible();
});

test("EP1 exposes read-only modules and independent support", async ({ page }, testInfo) => {
  test.setTimeout(240_000);
  const errors: string[] = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.goto("/drama?drama=ai_videos%2Fshengji_zhilu&module=story&episode=ep01");
  await expect(page.getByRole("heading", { name: "魔兽世界", exact: true })).toBeVisible({ timeout: 45_000 });
  const storyText = page.getByLabel("故事正文");
  await expect(storyText).toBeVisible();
  await expect(storyText).toHaveText(/\S/);
  const originalStory = await storyText.innerText();
  await expect(page.locator(".episode-workflow textarea, .episode-workflow input")).toHaveCount(0);
  const drama = page.locator('.tree-item[data-path="ai_videos/shengji_zhilu"]');
  if (await drama.getAttribute("aria-expanded") !== "true") await drama.getByRole("button", { name: "Expand", exact: true }).click();
  for (const label of ["0_research", "2_故事", "3_影视改编", "4_Prompt编译与出片", "5_剪辑", "6_声音与音乐", "7_成片交付"]) {
    await expect(page.getByText(label, { exact: true })).toBeVisible();
  }
  await expect(page.getByText("EP1 创作", { exact: true })).toHaveCount(0);
  for (const [module, heading] of [["filming", "影视改编"], ["prompts", "Prompt 编译与出片"]]) {
    const stage = page.locator(`.tree-item[data-path="ai_videos/shengji_zhilu/stages/${module}"]`);
    const url = page.url();
    if (await stage.getAttribute("aria-expanded") !== "true") await stage.click();
    await expect(stage).toHaveAttribute("aria-expanded", "true");
    expect(page.url()).toBe(url);
    await page.locator(`.tree-item[data-path="ai_videos/shengji_zhilu/episodes/ep01/${module}"]`).click();
    await expect(page.getByRole("heading", { name: heading, exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: /保存草稿|确定版本|编译 Prompt|添加镜头/ })).toHaveCount(0);
    await stage.click();
    await expect(stage).toHaveAttribute("aria-expanded", "false");
    await expect(page.locator(`.tree-item[data-path="ai_videos/shengji_zhilu/episodes/ep01/${module}"]`)).toHaveCount(0);
    await stage.click();
  }
  const dramaBranch = page.locator('.tree-item[data-path^="ai_videos/shengji_zhilu/"]');
  await expect(dramaBranch.filter({ hasText: "3_大纲" })).toHaveCount(0);
  await page.goto("/file/" + encodeURIComponent("ai_videos/shengji_zhilu/episodes/ep01/state_changes.md"));
  await expect(page.getByRole("heading", { name: "EP1 · 状态变化", exact: true })).toBeVisible({ timeout: 45_000 });
  const library = page.locator('.tree-item[data-path="ai_videos/shengji_zhilu/stages/continuity/library"]');
  await expect(library).toContainText("资产库", { timeout: 45_000 });
  await expect(page.getByRole("button", { name: "立即评分", exact: true })).toHaveCount(0);
  await expect(page.getByRole("group", { name: "出片三步：定版 → 拼接 → 整集字幕", exact: true })).toHaveCount(0);
  await expect(page.getByText("承接：EP1无前集，初始状态随故事确定。", { exact: false })).toBeVisible();
  await expect(page.getByRole("button", { name: "Edit file", exact: true })).toHaveCount(0);
  await library.click();
  await expect(page).toHaveURL(/\/asset-library\?drama=shengji_zhilu/);
  await expect(page.getByText(/资产总览|角色画廊/)).toHaveCount(0);
  const research = page.locator('.tree-item[data-path="ai_videos/shengji_zhilu/0_research"]');
  if (await research.getAttribute("aria-expanded") === "false") await research.click();
  await page.getByText("世界规则", { exact: true }).click();
  await expect(page.getByRole("heading", { name: "世界规则", exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Edit file", exact: true })).toHaveCount(0);
  const stage = page.locator('.tree-item[data-path="ai_videos/shengji_zhilu/stages/story"]');
  if (await stage.getAttribute("aria-expanded") === "false") await stage.click();
  await page.locator('.tree-item[data-path="ai_videos/shengji_zhilu/episodes/ep01/story"]').click();
  await expect(storyText).toHaveText(originalStory, { useInnerText: true });
  expect(errors).toEqual([]);
  await testInfo.attach("ep01-workspace", { body: await page.screenshot({ fullPage: true }), contentType: "image/png" });
});
