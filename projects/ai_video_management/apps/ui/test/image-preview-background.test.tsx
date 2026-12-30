import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { expect, it, vi } from "vitest";
import { Reader } from "../src/components/Reader";

vi.mock("../src/api", () => ({
  mediaUrl: (path: string) => `/api/media?path=${encodeURIComponent(path)}`,
  fetchFile: vi.fn(), archiveMedia: vi.fn(), deleteMedia: vi.fn(),
  extractCharacterViews: vi.fn(), unarchiveMedia: vi.fn(),
}));
vi.mock("../src/lib/fileEvents", () => ({ useFileChanges: () => undefined }));
vi.mock("../src/markdown/renderer", () => ({ Renderer: () => null }));
vi.mock("../src/components/CharacterReelPanel", () => ({ CharacterReelPanel: () => null }));

it("switches the preview background without changing the original image source", async () => {
  const path = "ai_videos/edu_videos/hotspots/assets/white-labels.png";
  render(<MemoryRouter initialEntries={[`/file/${encodeURIComponent(path)}`]}>
    <Reader knownPaths={[path]} onSaved={vi.fn()} />
  </MemoryRouter>);
  const image = await screen.findByAltText("white-labels.png");
  const source = image.getAttribute("src");
  expect(image.parentElement).toHaveAttribute("data-background", "light");
  fireEvent.click(screen.getByRole("button", { name: "深色背景" }));
  expect(image.parentElement).toHaveAttribute("data-background", "dark");
  expect(screen.getByRole("button", { name: "深色背景" })).toHaveAttribute("aria-pressed", "true");
  expect(image).toHaveAttribute("src", source);
  fireEvent.click(screen.getByRole("button", { name: "浅色背景" }));
  expect(image.parentElement).toHaveAttribute("data-background", "light");
});
