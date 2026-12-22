import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { expect, it } from "vitest";
import { ToolsNav } from "../src/components/ToolsNav";
it("导航提供创作工作台，不展示内部脚本树", () => {
 render(<MemoryRouter><ToolsNav /></MemoryRouter>);
 expect(screen.getByRole("link", { name: /创作工作台/ })).toHaveAttribute("href", "/tools");
 expect(screen.queryByRole("tree")).not.toBeInTheDocument();
});
