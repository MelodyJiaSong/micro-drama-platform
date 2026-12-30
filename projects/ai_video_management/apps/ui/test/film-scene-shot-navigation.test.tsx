import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { EpisodeFilmPreview } from "../src/components/EpisodeFilmPreview";
import { filmShotLabels, type PreviewNotes } from "../src/lib/episodePreview";
import { matchesNavigation } from "../src/lib/globalWorkflow";

afterEach(() => { cleanup(); vi.restoreAllMocks(); });
const path = "ai_videos/edu_videos/tansuo/t11_artery";
const notes: PreviewNotes = {
  video: `${path}/final.mp4`, duration: 40,
  chapters: [{ id: "s1", title: "医院", t: 0 }, { id: "s2", title: "血管", t: 12 }],
  items: [{ t: 0, end: 12, title: "V01 · 提问", chapter: "s1" },
    { t: 12, end: 20, title: "V04 · 红细胞", chapter: "s2" },
    { t: 20, end: 40, title: "V06 · 运输", chapter: "s2" }],
  languages: [{ lang: "zh", label: "中文", preview: "" }, { lang: "en", label: "English", preview: "" }],
};

it("numbers shots within each scene while retaining source titles in the saved data", () => {
  expect(filmShotLabels(notes.items!, notes.chapters!).map(item => [item.label, item.title])).toEqual([
    ["Scene 1 · st1", "提问"], ["Scene 2 · st1", "红细胞"], ["Scene 2 · st2", "运输"],
  ]);
  expect(notes.items![2].title).toBe("V06 · 运输");
});

it("seeks a sidebar scene/shot link after metadata loads and shows visible shot labels", () => {
  vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
  Element.prototype.scrollIntoView = vi.fn();
  const { container } = render(<MemoryRouter initialEntries={[`/episode-preview?path=${path}&scene=s2&shot=st2`]}>
    <EpisodeFilmPreview path={path} dramaPath="ai_videos/edu_videos/tansuo" episode="t11_artery" notes={notes} revision={0} />
  </MemoryRouter>);
  const video = container.querySelector("video")!;
  fireEvent.loadedMetadata(video);
  expect(video.currentTime).toBeCloseTo(20.05);
  const track = screen.getByLabelText("时间线");
  expect(within(track).getAllByRole("button").map(button => button.textContent)).toEqual(["st1", "st1", "st2"]);
  expect(within(track).getByRole("button", { name: "跳到 Scene 2 · st2" }).getAttribute("aria-current")).toBe("step");
  expect(screen.getByRole("link", { name: "English" }).getAttribute("href")).toContain("scene=s2&shot=st2&lang=en");
  fireEvent.click(within(track).getByRole("button", { name: "跳到 Scene 1 · st1" }));
  expect(video.currentTime).toBeCloseTo(0.05);
  expect(within(track).getByRole("button", { name: "跳到 Scene 1 · st1" }).getAttribute("aria-current")).toBe("step");
});

it("keeps chapter navigation on the requested scene when its first item starts after the chapter boundary", () => {
  vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
  Element.prototype.scrollIntoView = vi.fn();
  const gapNotes: PreviewNotes = {
    ...notes,
    items: [{ t: 0.35, end: 12, title: "V01 · 提问", chapter: "s1" },
      { t: 12.35, end: 20, title: "V04 · 红细胞", chapter: "s2" },
      { t: 20, end: 40, title: "V06 · 运输", chapter: "s2" }],
  };
  const { container } = render(<MemoryRouter initialEntries={[`/episode-preview?path=${path}`]}>
    <EpisodeFilmPreview path={path} dramaPath="ai_videos/edu_videos/tansuo" episode="t11_artery" notes={gapNotes} revision={0} />
  </MemoryRouter>);
  const video = container.querySelector("video")!;
  fireEvent.loadedMetadata(video);
  fireEvent.click(screen.getByRole("tab", { name: "Scene 2" }));
  expect(video.currentTime).toBeCloseTo(12.4);
  expect(screen.getByRole("tab", { name: "Scene 2" })).toHaveAttribute("aria-selected", "true");
  expect(screen.getByRole("button", { name: "跳到 Scene 2 · st1" })).toHaveAttribute("aria-current", "step");
  fireEvent.click(screen.getByRole("tab", { name: "Scene 1" }));
  expect(video.currentTime).toBeCloseTo(0.4);
  expect(screen.getByRole("tab", { name: "Scene 1" })).toHaveAttribute("aria-selected", "true");
});

it("does not highlight the episode or a sibling shot as the selected scene/shot", () => {
  const search = `?path=${path}&scene=s2&shot=st2`;
  expect(matchesNavigation(`/episode-preview?path=${path}`, "/episode-preview", search)).toBe(false);
  expect(matchesNavigation(`/episode-preview?path=${path}&scene=s2&shot=st1`, "/episode-preview", search)).toBe(false);
  expect(matchesNavigation(`/episode-preview?path=${path}&scene=s2&shot=st2`, "/episode-preview", search)).toBe(true);
});
