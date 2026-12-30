import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import AssetLibrary from "../src/components/AssetLibrary";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it("资产库遇到纯文本 500 可重试，仍展示服务端的登记错误", async () => {
  const request = vi.fn()
    .mockResolvedValueOnce(new Response("Internal Server Error", {status: 500}))
    .mockResolvedValueOnce(new Response("Internal Server Error", {status: 500}))
    .mockResolvedValueOnce(Response.json({detail: "资产登记不一致"}, {status: 409}));
  vi.stubGlobal("fetch", request);
  render(<MemoryRouter><AssetLibrary /></MemoryRouter>);
  expect(await screen.findByRole("alert", {}, {timeout: 4000})).toHaveTextContent("HTTP 500");
  fireEvent.click(screen.getByRole("button", {name: "重新加载"}));
  expect(await screen.findByText("资产登记不一致")).toBeInTheDocument();
  expect(request).toHaveBeenCalledTimes(3);
});
