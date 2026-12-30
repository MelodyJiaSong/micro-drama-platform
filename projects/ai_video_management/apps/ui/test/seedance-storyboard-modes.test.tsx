import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { EpisodeFilmPreview } from "../src/components/EpisodeFilmPreview";
import type { PreviewNotes, SeedancePlan } from "../src/lib/episodePreview";

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

function openVideo(stalePrompt = false) {
  const path = "ai_videos/test/episodes/ep01/previews/board";
  const seedance: SeedancePlan = { cutSha256: "cut", model: "Seedance 2.5", format: "16:9 · 720p",
    groups: [0, 1, 2].map(i => ({
      id: "group" + i, title: "镜头" + i, seconds: 4, prefix: "p", suffix: "s",
      promptPath: "p" + i, promptSha256: String(i), shots: [{ item: i + 1, text: "动作" + i }],
      inputs: [{ kind: "image", name: "场景" + i, path: i + ".png", bytes: 100, sha256: "ff", role: "布景", tag: "@图片1" }],
    })) };
  const notes: PreviewNotes = {
    kind: "storyboard", video: "preview.mp4", duration: 12, sha256: "cut",
    pairedPreview: { path: "paired.mp4", cutSha256: "cut", sha256: "4567" },
    chapters: [{id: "s1", t: 0, title: "S1 · 入口"}, {id: "s2", t: 4, title: "外场"}],
    items: [0, 1, 2].map(i => ({ chapter: i === 0 ? "s1" : "s2", title: "动作镜" + i,
      shot: i !== 2 ? "st1" : "st2", t: i * 4, end: i * 4 + 4 })),
    seedance, validation: seedance.groups.map((g, i) => ({
      id: g.id, sha256: stalePrompt ? "earlier" : g.promptSha256,
      checks: [{ label: "引用", status: "failed", reason: "复核第" + i + "项" }],
    })),
  };
  vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
  vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => undefined);
  return render(<MemoryRouter initialEntries={["/episode-preview?path=" + path]}>
    <EpisodeFilmPreview path={path} dramaPath="ai_videos/test" episode="ep01" notes={notes} revision={1} />
  </MemoryRouter>);
}

it("keeps the master and scopes the input review to the selected scene and shot", () => {
  const {container} = openVideo();
  const master = container.querySelector("video")!;
  master.playbackRate = 1.25;
  master.volume = .3125;
  master.currentTime = 1.2;
  fireEvent.timeUpdate(master);
  const board = screen.getByRole("button", { name: "故事板预览" });
  expect(board).toHaveAttribute("aria-pressed", "true");
  fireEvent.click(screen.getByRole("button", { name: "Seedance 逐场逐镜审看" }));
  expect(master.currentTime).toBe(1.2);
  fireEvent.change(screen.getByLabelText("审看场次"), { target: {value: "s2"} });
  expect(master.currentTime).toBeCloseTo(4.05);
  const shots = screen.getByLabelText("审看镜头");
  expect(within(shots).getAllByRole("option")).toHaveLength(2);
  fireEvent.change(shots, { target: {value: "2"} });
  expect(master.currentTime).toBeCloseTo(8.05);
  expect(screen.getByText("动作2")).toBeVisible();
  expect(screen.getByRole("button", { name: "@图片1 场景2" })).toBeVisible();
  fireEvent.click(screen.getByText("输入核验", {exact:false}));
  expect(screen.getByText("复核第2项",{exact:false})).toBeVisible();
  fireEvent.click(board);
  expect(master).toBe(container.querySelector("video"));
  expect(master.volume).toBe(.3125);
  expect(master.playbackRate).toBe(1.25);
  expect(master.currentTime).toBeCloseTo(8.05);
  fireEvent.click(screen.getByRole("button",{ name:"逐镜输入清单" }));
  expect(container.querySelectorAll(".sd-shot")).toHaveLength(3);
  fireEvent.change(screen.getByRole("combobox"),{target:{value:"s1"}});
  expect(container.querySelectorAll(".sd-shot")).toHaveLength(1);
  expect(container.querySelector(".sd-original")?.textContent).toContain("SHA-256");
  fireEvent.click(screen.getByText("定位到本镜"));
  expect(master.currentTime).toBeCloseTo(.05);
  expect(screen.getByLabelText("审看场次")).toHaveValue("s1");
});
it("does not imply stale input verification covers a revised prompt", () => 