import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { RegeneratePanel } from "../src/components/RegeneratePanel";
import { fetchStages, postRegenPrompt } from "../src/api";

vi.mock("../src/api", () => ({
  fetchStages: vi.fn(), postRegenPrompt: vi.fn(), ApiError: class extends Error {},
}));

const props = { projectType: "development", projectName: "example", stageId: "final_specs", initiallyOpen: true };
const stage = { id: "spec", label: "Specification", folder: "final_specs", invocation: "Update", modules: [
  { id: "body", label: "Spec document", relative_path: "final_specs/spec.md", description: "Text" },
] };
afterEach(() => { cleanup(); vi.resetAllMocks(); });

it.each(["ai_video", "edu_video"])("never provides software instructions for %s", (projectType) => {
  const { container } = render(<RegeneratePanel {...props} projectType={projectType} />);
  expect(container.childElementCount).toBe(0);
  expect(fetchStages).not.toHaveBeenCalled();
});

it("uses only the returned catalog, resolves folders to IDs and retries failed reads", async () => {
  vi.mocked(fetchStages).mockRejectedValueOnce(new Error("offline")).mockResolvedValueOnce([stage]);
  vi.mocked(postRegenPrompt).mockResolvedValue({
    prompt: "Selected output", warning: null, selected_stages_count: 1, follow_ups_count: 0,
    autonomous: false, bytes: 15,
  });
  render(<RegeneratePanel {...props} />);
  await screen.findByRole("alert");
  expect(screen.queryByText("Spec document")).toBeNull();
  const build = screen.getByRole("button", { name: "Build prompt" }) as HTMLButtonElement;
  expect(build.disabled).toBe(true);
  fireEvent.click(screen.getByText("Retry"));
  const item = await screen.findByLabelText("Spec document");
  fireEvent.click(item);
  expect(build.disabled).toBe(true);
  fireEvent.click(item);
  fireEvent.click(build);
  await waitFor(() => expect(postRegenPrompt).toHaveBeenCalledWith(expect.objectContaining({
    stages: ["spec"], modules: { spec: ["body"] },
  })));
  await screen.findByText("Selected output");
  fireEvent.click(item);
  expect(screen.queryByText("Selected output")).toBeNull();
});

it("never substitutes other outputs for an unregistered folder", async () => {
  vi.mocked(fetchStages).mockResolvedValue([stage]);
  render(<RegeneratePanel {...props} stageId="unknown" />);
  await screen.findByRole("alert");
  expect(screen.queryByText("Spec document")).toBeNull();
  expect(postRegenPrompt).not.toHaveBeenCalled();
});
