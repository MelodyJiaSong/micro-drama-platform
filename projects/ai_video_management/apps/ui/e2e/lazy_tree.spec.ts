import { expect as browserExpect, test } from "@playwright/test";

const expect = browserExpect.configure({ timeout: 45_000 });

test("home, deep links and folder clicks fetch only the requested branches", async ({ page }) => {
  const project = "ai_videos/demo", other = "ai_videos/other";
  const folder = project + "/materials";
  const stub = (path: string) => ({ type: "directory", path, name: path.split("/").pop(), lazy: true, children: [] });
  const calls: string[] = [];
  // The mocked tree has no external writers. Ignore unrelated live repo changes.
  await page.route("**/api/events", route => route.fulfill({ status: 204 }));
  await page.route("**/api/tree**", async route => {
    const url = new URL(route.request().url());
    const path = url.searchParams.get("path") ?? "";
    calls.push(url.pathname + path);
    if (url.pathname === "/api/tree/index") return route.fulfill({ json: {
      type: "section", name: "root", path: "", children: [{ type: "section", name: "AI Videos", path: "",
        children: [project, other].map(key => ({ ...stub(key), is_drama: true, branch: true })) }],
    } });
    if (url.pathname === "/api/tree/branch") return route.fulfill({ json: {
      ...stub(path), lazy: false, is_drama: true, children: [stub(path + "/materials")],
    } });
    if (url.pathname === "/api/tree/subtree" && url.searchParams.get("depth") === "1"
      && url.searchParams.get("shallow") === "1") {
      return route.fulfill({ json: { ...stub(path), children: [stub(path + "/characters")] } });
    }
    return route.abort();
  });
  const row = (path: string) => page.locator('[data-path="' + path + '"]');
  await page.goto("/");
  await row("ai_videos").click();
  await expect(row(project)).toBeVisible();
  expect(calls).toEqual(["/api/tree/index"]);
  await row(project).locator(".tree-disclosure").click();
  await expect(row(folder)).toBeVisible();
  await row(folder).click();
  await expect(row(folder + "/characters")).toBeVisible();
  await row(folder).click();
  await row(folder).click();
  await expect(row(folder + "/characters")).toBeVisible();
  expect(calls).toEqual(["/api/tree/index", "/api/tree/branch" + project, "/api/tree/subtree" + folder]);
  calls.length = 0;
  await page.goto("/drama?drama=" + encodeURIComponent(other));
  await expect(page.locator("main")).toContainText("other");
  expect(calls).toEqual(["/api/tree/index", "/api/tree/branch" + other]);
});
