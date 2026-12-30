import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import SeedanceInputsPage from "../src/components/SeedanceInputsPage";

vi.mock("../src/lib/fileEvents", () => ({useFileChanges: () => undefined}));
afterEach(() => {cleanup(); vi.unstubAllGlobals()});

it.each(["硬切","连续跟拍"])("links to both rooms of a recorded %s in one instance", async kind => {
  const scene = "xianjian_retake/ep01/s4";
  const environment = {
    title:"大堂", deck:"sets", card:"hall", instance:"yuhang", unit:"s4", gaps:[],
    locationCues:[{kind, frame:5589, title:"厨房", deck:"sets", card:"kitchen",
      evidence:"灶间第一帧", home:"kitchen", space:"yuhang.kitchen"}]
  };
  const plan = {scene, scenes:[scene], shots:[{shot:"st5", group:"A", seconds:4, inputs:[], environment}]};
  vi.stubGlobal("fetch", vi.fn(async () => ({ok:true, json:async () => plan})));
  render(<MemoryRouter initialEntries={["/seedance-inputs?scene="+scene]}><SeedanceInputsPage/></MemoryRouter>);
  const kitchen = await screen.findByRole("link", {name:/厨房/});
  expect(kitchen.parentElement).toHaveTextContent("原片第 5589 帧 · "+kind);
  expect(kitchen.parentElement).toHaveTextContent("灶间第一帧");
  const common = "/drama?drama=ai_videos%2Fxianjian_retake&deck=sets&id=";
  expect(kitchen).toHaveAttribute("href", common+"kitchen&instance=yuhang");
  expect(screen.getByRole("link", {name:/大堂/})).toHaveAttribute("href", common+"hall&instance=yuhang");
});
