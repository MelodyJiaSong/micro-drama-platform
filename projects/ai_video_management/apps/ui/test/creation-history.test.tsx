import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { CreationHistory } from "../src/components/CreationHistory";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const response = (body: unknown): Response => ({ ok: true, text: async () => JSON.stringify(body) } as Response);

it("重新打开历史仍显示预览下载，分页只读取本地历史", async () => {
  const fetch = vi.fn(async (_url: string) => response({ total: 13, items: [{ id: "saved-id", mode: "audio", state: "completed", prompt: "已保存的配音", created_at: 1700000000, artifacts: [{ kind: "audio", submit_id: "saved-id", name: "voice.mp3" }] }] }));
  vi.stubGlobal("fetch", fetch);
  const first = render(<CreationHistory mode="audio" />);
  fireEvent.change(screen.getByRole("combobox", { name: "查看范围" }), { target: { value: "all" } });
  await screen.findByText("已保存的配音");
  expect(first.container.querySelector("audio")).toHaveAttribute("controls");
  expect(screen.getByRole("link", { name: "下载音频" })).toHaveAttribute("href", "/api/tools/artifact?submit_id=saved-id&name=voice.mp3");
  fireEvent.click(screen.getByRole("button", { name: "下一页" }));
  await waitFor(() => expect(fetch).toHaveBeenLastCalledWith("/api/tools/history?mode=audio&offset=12&limit=12&search=&auditions=false&model=", { cache: "no-store" }));
  first.unmount();
  render(<CreationHistory mode="audio" />);
  fireEvent.change(screen.getByRole("combobox", { name: "查看范围" }), { target: { value: "all" } });
  await screen.findByText("已保存的配音");
  expect(fetch.mock.calls.every(([url]) => String(url).startsWith("/api/tools/history?"))).toBe(true);
});
