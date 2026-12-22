import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { CodexImageStudio } from "../src/components/CodexImageStudio";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it("从 UI 参数调用通用图片工具并显示生成结果", async () => {
  const calls: Record<string, unknown>[] = [];
  vi.stubGlobal("fetch", vi.fn(async (_url: string, init?: RequestInit) => {
    calls.push(JSON.parse(String(init?.body)) as Record<string, unknown>);
    return { ok: true, status: 200, text: async () => JSON.stringify({ task_id: "task", path: "ai_videos/_research/service_tests/ui_tools/image-task.png", thread_id: "thread", cost: "未知" }) } as Response;
  }));
  render(<CodexImageStudio available={true} />);
  fireEvent.change(screen.getByLabelText("画面提示词"), { target: { value: " generic image test " } });
  fireEvent.click(screen.getByRole("button", { name: "生成图片" }));
  expect(await screen.findByText("图片已保存")).toBeInTheDocument();
  expect(calls[0]).toMatchObject({ prompt: " generic image test ", aspect: "16:9", transparent: false });
  expect(screen.getByRole("img").getAttribute("src")).toContain("image-task.png");
});
