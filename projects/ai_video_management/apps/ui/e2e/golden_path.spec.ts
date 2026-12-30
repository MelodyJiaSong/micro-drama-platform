import { test, expect } from "@playwright/test";

/** Golden-path e2e — single-section AI Videos focus: the home page, the
 * Origin/Host gate and the sandbox. (The old shot / shotlist / Seedream /
 * locked-block / project-type views and their wukong_juexing fixtures went
 * with follow-up 233.)
 */

test.beforeEach(async ({ page }) => {
  page.on("pageerror", (err) => {
    throw new Error(`React reconciliation threw: ${err.message}`);
  });
  page.on("console", (msg) => {
    if (msg.type() === "error") throw new Error(`console.error: ${msg.text()}`);
  });
});

test("home page has exactly five collapsed navigation groups", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("navigation", { name: "File tree" })).toBeVisible();
  const groups = page.locator("nav.sidebar [data-nav-root]");
  await expect(groups).toHaveCount(5);
  expect(await groups.evaluateAll(rows => rows.map(row => row.getAttribute("data-nav-root"))))
    .toEqual(["Eval Suite", "审查单", "工作流", "AI Videos", "_transient"]);
  await expect(page.locator('nav.sidebar [data-nav-root][aria-expanded="false"]')).toHaveCount(5);
  const styles = await groups.evaluateAll(rows => rows.map(row => {
    const css = getComputedStyle(row);
    return [css.fontWeight, css.fontSize, css.lineHeight, row.getBoundingClientRect().height,
      row.firstElementChild!.getBoundingClientRect().x];
  }));
  expect(new Set(styles.map(style => JSON.stringify(style))).size).toBe(1);
  expect(styles[0][0]).toBe("400");
  await expect(groups.nth(1)).not.toContainText("☑");
  await groups.nth(0).click();
  await groups.nth(1).click();
  await groups.nth(2).getByRole("button").click();
  await groups.nth(3).click();
  await groups.nth(4).click();
  await expect(page.locator('nav.sidebar [data-nav-root][aria-expanded="true"]')).toHaveCount(5);
  await expect(page.locator('[data-path="ai_videos/public_assets"]')).toHaveAttribute("aria-level", "2");
  await page.getByRole("button", { name: "折叠全部" }).click();
  await expect(page.locator('nav.sidebar [data-nav-root][aria-expanded="false"]')).toHaveCount(5);
});

test("Origin/Host gate: PUT from foreign Origin returns 403", async ({ request }) => {
  const r = await request.put("/api/file", {
    headers: {
      Origin: "http://evil.example.com",
      "If-Unmodified-Since": new Date().toUTCString(),
    },
    data: { path: "ai_videos/shengji_zhilu/README.md", content: "test" },
  });
  expect(r.status()).toBe(403);
});

test("Out-of-sandbox paths return 404", async ({ request }) => {
  // Anything not under ai_videos/ is invisible to the sandbox.
  const probes = ["node_modules/anything.md", "../escape.md", "random_top_level/file.md"];
  for (const probe of probes) {
    const r = await request.get(`/api/file?path=${encodeURIComponent(probe)}`);
    expect(r.status()).toBe(404);
  }
});

test("temporary pages keep the same sidebar and remove only their link", async ({ page }) => {
  const row = { href: "/pose-match-v1/index.html", title: "机位与姿态对照" };
  let removed = false;
  await page.route("**/api/navigation/transient", route => {
    if (route.request().method() === "POST") {
      expect(route.request().postDataJSON()).toEqual({ ...row, action: "remove" });
      removed = true;
    }
    return route.fulfill({ json: removed ? [] : [row] });
  });
  await page.goto("/");
  await page.getByRole("button", { name: "_transient" }).click();
  await page.getByRole("link", { name: row.title }).click();
  await page.reload();
  const nav = page.frameLocator("#project-navigation").locator("nav.sidebar");
  await expect(nav.locator("[data-nav-root]")).toHaveCount(5);
  await nav.getByRole("button", {name: "移除 " + row.title}).click();
  await expect(nav).toContainText("暂无临时页面");
  await nav.locator('[data-nav-root="Eval Suite"]').click();
  await nav.getByRole("link", {name:"总览", exact:true}).click();
  await expect(page).toHaveURL(/\/evals$/);
});
