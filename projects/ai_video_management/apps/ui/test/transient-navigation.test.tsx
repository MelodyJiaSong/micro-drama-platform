import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Link } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { TransientNav } from "../src/components/TransientNav";

const flat = { title: "普通 · 对照", href: "/comparison/index.html" };
const a = { title: "人物 › 甲 › v001 › 画面", href: "/file/a/b.png" };
const b = { title: "人物 › 乙 › v001 › 画面", href: "/file/x/y.png" };
const c = { title: "人物 › 乙 › v001 › 视频", href: "/file/x/c.mp4" };
function registry() {
  let rows = [flat, a, b, c];
  const fetcher = vi.fn(async (url: string, init?: RequestInit) => {
    expect(url).toBe("/api/navigation/transient");
    if (init?.method === "POST") {
      const data = JSON.parse(String(init.body));
      expect(data.action).toBe("remove");
      rows = rows.filter(r => r.href !== data.href);
    }
    return { ok: true, json: async () => [...rows] };
  });
  vi.stubGlobal("fetch", fetcher);
  return fetcher;
}
const button = (name: string) => screen.getByRole("button", { name });
const click = (name: string) => fireEvent.click(button(name));
const link = (name: string) => screen.getByRole("link", { name });
const site = (start: string, version = 0) => <MemoryRouter initialEntries={[start]}>
  <TransientNav collapseVersion={version} />
  <Link to={b.href}>转到乙</Link>
</MemoryRouter>;
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it("shows ungrouped links and distinguishes repeated titles by their nested paths", async () => {
  registry();
  render(site("/"));
  click("_transient");
  expect(await screen.findByRole("link", { name: flat.title })).toHaveAttribute("href", flat.href);
  expect(screen.queryByText("甲")).toBeNull();
  expect(button("人物")).toHaveTextContent("3");
  click("人物"); click("甲"); click("v001");
  expect(link(a.title)).toHaveTextContent("画面");
  expect(link(a.title)).toHaveAttribute("href", a.href);
  click("乙");
  const second = screen.getByTitle("人物 › 乙 › v001");
  expect(second).toHaveAttribute("aria-expanded", "false");
  fireEvent.click(second);
  expect(screen.getAllByText("画面")).toHaveLength(2);
  expect(link(b.title)).toHaveAttribute("href", b.href);
  expect(link(c.title)).toHaveAttribute("href", c.href);
  click("甲");
  expect(screen.queryByRole("link", { name: a.title })).toBeNull();
  expect(link(b.title)).toBeVisible();
});

it("reveals deep links, tracks client navigation and respects collapse after focus changes", async () => {
  const fetcher = registry();
  const ui = render(site("/file/a%2Fb.png"));
  expect(await screen.findByRole("link", { name: a.title })).toHaveAttribute("aria-current", "page");
  expect(button("乙")).toHaveAttribute("aria-expanded", "false");
  fireEvent.click(link("转到乙"));
  expect(await screen.findByRole("link", { name: b.title })).toHaveAttribute("aria-current", "page");
  expect(link(a.title)).not.toHaveAttribute("aria-current");
  click("乙");
  fireEvent.focus(window);
  await waitFor(() => expect(fetcher.mock.calls.length).toBeGreaterThan(1));
  expect(button("乙")).toHaveAttribute("aria-expanded", "false");
  ui.rerender(site("/file/a%2Fb.png", 1));
  expect(button("_transient")).toHaveAttribute("aria-expanded", "false");
  click("_transient");
  expect(button("人物")).toHaveAttribute("aria-expanded", "false");
});

it("removes only the requested leaf and prunes the empty path without touching siblings", async () => {
  const fetcher = registry();
  render(site(b.href));
  await screen.findByRole("link", { name: b.title });
  click("移除 " + b.title);
  await waitFor(() => expect(screen.queryByRole("link", { name: b.title })).toBeNull());
  const post = fetcher.mock.calls.find(([, init]) => init?.method === "POST");
  expect(JSON.parse(String(post?.[1]?.body))).toEqual({ ...b, action: "remove" });
  expect(link(c.title)).toBeVisible();
  click("移除 " + c.title);
  await waitFor(() => expect(screen.queryByText("乙")).toBeNull());
  expect(button("甲")).toBeVisible();
  expect(link(flat.title)).toBeVisible();
});
