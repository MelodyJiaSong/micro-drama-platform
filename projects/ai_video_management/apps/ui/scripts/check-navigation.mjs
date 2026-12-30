import { chromium } from "playwright";

const [input, mode, label] = process.argv.slice(2);
const url = new URL(input);
if (!["http://127.0.0.1:8766", "http://127.0.0.1:5174"].includes(url.origin)
    || url.username || url.password || !["--via", "--transient"].includes(mode) || !label?.trim())
  throw Error("指定管理应用网址及 --via '目录 > 页面' 或 --transient '临时页标题'");
const roots = ["Eval Suite", "审查单", "工作流", "AI Videos", "_transient"];
const parts = label.split(" › ").map(s => s.trim());
const groups = parts.every(Boolean) ? parts.slice(0, -1).map((_, i) => parts.slice(0, i + 1).join(" › ")) : [];
const path = mode === "--via" ? label.split(">").map(s => s.trim()) : ["_transient", ...groups, label];
if (!roots.includes(path[0])) throw Error("未知一级目录");
const browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL || "chrome" });
const endpoint = url.origin + "/api/navigation/transient";
const href = url.pathname + url.search + url.hash;
const normalize = input => {
  const u = new URL(input);
  u.searchParams.sort();
  return u.href;
};

async function shell(page) {
  const nav = page.frames().length > 1 && await page.locator("#project-navigation").count()
    ? page.frameLocator("#project-navigation").locator("nav.sidebar") : page.locator("nav.sidebar");
  await nav.waitFor();
  if (await nav.count() !== 1 || await page.locator("main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)").count())
    throw Error("页面必须只保留一个左栏");
  const labels = await nav.locator("[data-nav-root]").evaluateAll(rows => rows.map(row => row.dataset.navRoot));
  if (JSON.stringify(labels) !== JSON.stringify(roots)) throw Error("五个导航目录缺失或顺序错误");
  return nav;
}
async function verify(page, response) {
  if (!response?.ok() || normalize(page.url()) !== normalize(input)) throw Error("目标地址不可用或被重定向");
  await shell(page);
  await page.locator("main h1, main h2, main article, main .markdown-view p, main video, main audio, main img, main .media-view a[download], body > h1, body > header, body > section").first().waitFor({state:"visible",timeout:90000});
  if (normalize(page.url()) !== normalize(input)) throw Error("页面跳转后地址不一致");
}
try {
  if (mode === "--transient") {
    const probe = await browser.newPage();
    probe.setDefaultTimeout(90000);
    await verify(probe, await probe.goto(input, { waitUntil: "domcontentloaded" }));
    const response = await probe.request.post(endpoint, { headers: { Origin: url.origin },
      data: { action: "register", href, title: label } });
    if (!response.ok()) throw Error("登记失败 " + response.status());
    await probe.close();
  }
  const page = await browser.newPage();
  page.setDefaultTimeout(90000);
  await page.goto(url.origin, { waitUntil: "domcontentloaded" });
  const nav = await shell(page);
  // Public assets can have recurring labels such as 一层 and 状态 on one expanded path.
  // Resolve each segment against its actual parent in the flat ARIA tree.
  const publicBranch = mode === "--via" && path[0] === "AI Videos" && path[1] === "公共资产库";
  let parentPath = "";
  for (const [i, name] of path.entries()) {
    let item = i === 0 ? nav.locator('[data-nav-root="' + name + '"]')
      : mode === "--transient" && i < path.length - 1
        ? nav.getByTitle(name, { exact:true }).and(nav.locator(".temporary-nav [data-transient-group]"))
      : mode === "--transient" ? nav.getByRole("link", {name, exact:true}).and(nav.locator(".temporary-nav a")).filter({visible:true})
      : nav.getByText(name, {exact:true});
    await item.first().waitFor();
    if (publicBranch && i >= 2) {
      const children = await item.evaluateAll((labels, parent) => labels.flatMap((label, index) => {
        const current = label.closest(".tree-item");
        if (!current || !parent) return [];
        const depth = Number(current.getAttribute("aria-level"));
        for (let row = current.previousElementSibling; row; row = row.previousElementSibling) {
          if (!row.matches(".tree-item")) continue;
          const level = Number(row.getAttribute("aria-level"));
          if (level >= depth) continue;
          return level === depth - 1 && row.getAttribute("data-path") === parent ? [index] : [];
        }
        return [];
      }), parentPath);
      if (children.length !== 1) throw Error("上级目录下应有唯一入口 " + path.slice(0, i + 1).join(" > "));
      item = item.nth(children[0]);
    }
    if (await item.count() !== 1) throw Error("左栏重名，请使用唯一名称 " + name);
    if (publicBranch && i >= 1) {
      parentPath = await item.evaluate(node => node.closest(".tree-item")?.getAttribute("data-path") || "");
    }
    const row = item.locator("xpath=ancestor-or-self::*[@aria-expanded][1]");
    if (i + 1 < path.length && await row.count()) {
      if (await row.getAttribute("aria-expanded") !== "true") {
        const arrow = row.locator(":scope > .tree-disclosure:is(button)");
        await (await arrow.count() ? arrow : row).click();
      }
    } else await item.click();
  }
  await page.waitForURL(u => normalize(u.href) === normalize(input), { waitUntil: "domcontentloaded" });
  await verify(page, await page.reload({ waitUntil: "domcontentloaded" }));
  if (mode === "--transient" && groups.length && url.pathname.startsWith("/file/")) {
    const selected = (await shell(page)).locator('.temporary-nav a[aria-current="page"]');
    await selected.waitFor({ state: "visible" });
    if (await selected.getAttribute("href") !== href || await selected.getAttribute("aria-label") !== label)
      throw Error("刷新后左栏未选中目标入口");
  }
  console.log("已从左栏进入并刷新 " + (mode === "--transient" ? "_transient → " + label : path.join(" → ")));
} finally {
  await browser.close();
}
