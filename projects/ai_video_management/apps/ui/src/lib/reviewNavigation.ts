import type { TreeNode } from "../types";
import { capturePerson, surfaceItems, type Capture, type CaptureView, type CaptureItem } from "./gameCapture";

export const reviewHref = (drama: string, deck: string, fields: Record<string, string> = {}) =>
  "/drama?" + new URLSearchParams({ drama, deck, ...fields });

/** Convert source links in existing, signed-off storyboards without rewriting those files. */
export function gameReviewHref(href: string) {
  if (!href.startsWith("/game-capture?")) return href;
  const params = new URLSearchParams(href.slice(href.indexOf("?")));
  params.set("deck", "game");
  return "/drama?" + params;
}

export function matchesCapture(item: CaptureItem, query: string): boolean {
  return [item.id, item.title, item.note, item.subject, item.view, item.speaker, item.text, item.feedback]
    .join(" ").toLowerCase().includes(query.toLowerCase().trim());
}

export type CaptureIndex = Record<string, Record<string, Capture>>;
export function gameTree(drama: string, path: string, captures: Record<string, Capture> = {}): TreeNode {
  const current = Object.values(captures)[0];
  const scenes = current?.scenes ?? [];
  const children = scenes.map(scene => {
    const data = captures[scene.id];
    const root = path + "/" + scene.id;
    const href = (params: Record<string, string>) => reviewHref(drama, "game", { scene: scene.id, ...params });
    const folder = (id: string, name: string, params: Record<string, string>, entries: TreeNode[] = []): TreeNode => ({
      type: entries.length ? "directory" : "file", path: root + id, name, navigation_href: href(params), children: entries,
    });
    const rows: TreeNode[] = [];
    if (data) {
      const items = surfaceItems(data, "items");
      const entry = (item: CaptureItem, view: CaptureView, who = ""): TreeNode => {
        const speaker = item.speaker && item.speaker !== who ? item.speaker + " · " : "";
        const title = item.text || item.title;
        const args: Record<string, string> = { view, item: item.id };
        if (view === "items") args.category = item.category;
        if (who) args.who = who;
        return folder("/" + view + "/" + item.id, speaker + title, args);
      };
      for (const check of data.checks) {
        const group = items.filter(item => item.category === check.id);
        if (!group.length && check.skip) continue;
        const people = new Set(group.map(capturePerson).filter(Boolean));
        const links = (who: string) => group.filter(item => capturePerson(item) === who)
          .map(item => entry(item, "items", who));
        const nested = people.size > 1 && (check.kind === "dialogue" || check.views.length)
          ? [...Array.from(people, who => folder("/" + check.id + "/" + who, who,
              { category: check.id, who }, links(who))), ...links("")]
          : group.map(item => entry(item, "items"));
        const suffix = group.some(i => i.issue || i.decision === "retake") ? " · 需补采" : " · " + group.length;
        rows.push(folder("/" + check.id, check.label + suffix, { category: check.id }, nested));
      }
      const review: TreeNode[] = [];
      if (data.casting) review.push(folder("/casting", "历次试镜", { view: "casting" },
        data.casting.roles.map(role => folder("/casting/" + role.character, role.name, { view: "casting", who: role.character }))));
      for (const [view, label] of [["retakes", "待补采"], ["past", "已替换"], ["examples", "取景参考"]] as const) {
        const values = surfaceItems(data, view);
        if (values.length || view === "retakes") review.push(folder("/" + view, label + " · " + values.length,
          { view }, values.map(it => entry(it, view))));
      }
      rows.push({ type: "directory", name: "采集记录", path: root + "/review", children: review });
    }
    return folder("", scene.id + " · " + scene.title, {}, rows);
  });
  return { type: children.length ? "directory" : "file", path, name: "游戏素材",
    ...(children.length ? { children } : { navigation_href: reviewHref(drama, "game") }) };
}

export function isCaptureSelection(href: string, params: URLSearchParams) {
  const target = new URLSearchParams(href.split("?")[1]);
  if (params.get("deck") !== "game" || target.get("drama") !== params.get("drama") ||
    target.get("scene") !== params.get("scene")) return false;
  if ((target.get("view") || "items") !== (params.get("view") || "items")) return false;
  if (params.has("item")) return target.get("item") === params.get("item");
  return !target.has("item") && ["category", "who"].every(key => target.get(key) === params.get(key));
}
