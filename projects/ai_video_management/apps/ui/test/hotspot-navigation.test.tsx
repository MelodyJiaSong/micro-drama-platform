import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, useLocation } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { Sidebar } from "../src/components/Sidebar";
import type { TreeNode } from "../src/types";

vi.mock("../src/components/GlobalWorkflowContext", () => ({ useGlobalWorkflow: () => ({ catalog: null, error: null }) }));
vi.mock("../src/lib/demoStatus", () => ({ useDemoStatus: () => new Map() }));
vi.mock("../src/components/ReviewNav", () => ({ ReviewNav: () => null }));
vi.mock("../src/components/ResearchNav", () => ({ ResearchNav: () => null }));
afterEach(cleanup);

const series = "ai_videos/edu_videos/redian_xiangying";
const day = `${series}/2026-11-28`;
const scan = `${day}/01_research`;
const report = `${scan}/report.md`;
const href = `/file/${encodeURIComponent(report)}`;
const file: TreeNode = { type: "file", name: "report.md", path: report, navigation_href: href };
const tree: TreeNode = { type: "section", name: "root", path: "", children: [
  { type: "section", name: "AI Videos", path: "", children: [
  { type: "section", name: "教学视频", path: "ai_videos/edu_videos", children: [
  { type: "directory", name: "redian_xiangying", display_name: "热点相迎", path: series, children: [
    { type: "directory", name: "2026-11-28", path: day, children: [
      { type: "directory", name: "01_research", display_name: "1 · Research：热点扫描", path: `${day}/01_research`, children: [
        file,
      ] },
      { type: "directory", name: "02_topic", display_name: "2 · Topic：深研与素材", path: `${day}/02_topic`, children: [] },
      { type: "directory", name: "03_production", display_name: "3 · Production：视频制作", path: `${day}/03_production`, children: [] },
    ] },
  ] },
  ] },
  ] },
] };

function Location(): JSX.Element {
  return <output aria-label="当前地址">{useLocation().pathname}</output>;
}

it("opens the date/module ancestors of the single daily report and keeps all three modules visible", () => {
  const onSelect = vi.fn();
  render(<MemoryRouter initialEntries={[href]}>
    <Sidebar tree={tree} currentPath={report} onSelect={onSelect} />
    <Location />
  </MemoryRouter>);
  for (const text of ["AI Videos", "教学视频", "热点相迎", "2026-11-28", "1 · Research：热点扫描", "report.md",
    "2 · Topic：深研与素材", "3 · Production：视频制作"]) {
    expect(screen.getByText(text)).toBeVisible();
  }
  fireEvent.click(screen.getByText("report.md"));
  expect(screen.getByLabelText("当前地址")).toHaveTextContent(href);
  expect(onSelect).not.toHaveBeenCalled();
  fireEvent.click(screen.getByText("2026-11-28"));
  expect(screen.queryByText("report.md")).not.toBeInTheDocument();
});
