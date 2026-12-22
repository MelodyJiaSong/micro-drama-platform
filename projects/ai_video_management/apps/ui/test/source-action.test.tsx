import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { EpisodeFilmPreview } from "../src/components/EpisodeFilmPreview";

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

it("pauses a source reel at the selected action frame and clears the strip on ordinary shots", () => {
  const pause = vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
  const { container } = render(<MemoryRouter><EpisodeFilmPreview path="ai_videos/test/episodes/ep01/previews/duel"
    dramaPath="ai_videos/test" episode="ep01" revision={1} videoLabel="实机取材"
    notes={{ title: "复战", video: "duel.mp4", duration: 10, images: [{ path: "design.png" }], items: [
      { title: "投掷", t: 0, end: 5, actionFrames: [
        { label: "出手前", image: "a.png", sourceMs: 5000, previewTime: .1 },
        { label: "出手中", image: "b.png", sourceMs: 5500, previewTime: 1.1 },
        { label: "出手后", image: "c.png", sourceMs: 6000, previewTime: 2.1 },
      ] },
      { title: "战果", t: 5, end: 10 },
    ] }} /></MemoryRouter>);
  const video = container.querySelector("video")!;
  expect(screen.getByRole("heading", { name: "影视构图参考" })).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: /出手中/ }));
  expect(pause).toHaveBeenCalled();
  expect(video.currentTime).toBeCloseTo(1.1);
  video.currentTime = 5.5;
  fireEvent.timeUpdate(video);
  expect(screen.queryByLabelText("交锋原帧")).toBeNull();
});

it("can pause at a later sample in the same chapter without clamping to the current item", () => {
  vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
  const { container } = render(<MemoryRouter><EpisodeFilmPreview path="ai_videos/test/episodes/ep01/previews/river"
    dramaPath="ai_videos/test" episode="ep01" revision={1} videoLabel="实机取材"
    notes={{ video: "river.mp4", duration: 12, items: [
      { chapter: "s1", title: "进门", t: 0, end: 4 },
      { chapter: "s1", title: "问路", t: 4, end: 12 },
    ], chapters: [{ id: "s1", title: "街头", t: 0, sourceBoard: {
      direction: "先看清街旁的茶楼",
      frames: [{ label: "转身", sourceMs: 8100, image: "river.png", previewTime: 8.1 }],
    } }] }} /></MemoryRouter>);
  fireEvent.click(screen.getByRole("button", { name: /转身/ }));
  expect(container.querySelector("video")!.currentTime).toBeCloseTo(8.1);
  expect(screen.getByText("先看清街旁的茶楼")).toBeTruthy();
});
