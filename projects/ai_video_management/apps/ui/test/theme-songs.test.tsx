import { afterEach, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import GameMusic from "../src/components/GameMusic";
import { DramaPage } from "../src/components/DramaPage";

afterEach(() => { cleanup(); localStorage.clear(); vi.unstubAllGlobals(); });

it.each([true, false])("opens the music URL without a continuity book (booksReady=%s)", async booksReady => {
  const path="ai_videos/xianjian_retake";
  const content=JSON.stringify([{code:"op0", title:"回首是余杭", takes:[{version:"A",sha256:"a".repeat(64)}]}]);
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({content}))));
  render(<MemoryRouter initialEntries={["/drama?drama="+path+"&deck=music&songs=1"]}>
    <DramaPage books={{}} booksReady={booksReady} tree={{type:"directory",name:"仙剑奇侠传",path,is_drama:true}} onChange={vi.fn()} />
  </MemoryRouter>);
  expect(await screen.findByLabelText("回首是余杭 A")).toBeTruthy();
});

it("selects one take per role and drops a changed recording", async () => {
  const songs = ["op1","op2","ed1","ed2"].map((code,i) => ({
    code, title:code, lyrics:"词稿", takes:["A","B"].map((version,j) => ({
      version, sha256:String(i*2+j+1).repeat(64), hook:20,
    })),
  }));
  vi.stubGlobal("fetch", vi.fn(() => Promise.resolve(new Response(JSON.stringify({content:JSON.stringify(songs)})))));
  const page = () => render(<MemoryRouter initialEntries={["/?deck=music&songs=1"]}>
    <GameMusic drama="ai_videos/xianjian_retake" />
  </MemoryRouter>);
  const view = page();
  fireEvent.click(await screen.findByLabelText("选用 op1 A"));
  fireEvent.click(screen.getByLabelText("选用 ed1 B"));
  fireEvent.click(screen.getByLabelText("选用 op2 B"));
  expect(screen.getByLabelText("选用 op1 A").getAttribute("aria-pressed")).toBe("false");
  const url=screen.getByText("导出选曲清单").getAttribute("href")!;
  const picks=JSON.parse(decodeURIComponent(url.split(",")[1]));
  expect(picks.map((p:{title:string})=>p.title)).toEqual(["op2","ed1"]);
  expect(picks[1].file).toMatch(/ed1\/B.mp3$/);
  view.unmount();
  songs[2].takes[1].sha256="f".repeat(64);
  page();
  expect((await screen.findByLabelText("选用 ed1 B")).getAttribute("aria-pressed")).toBe("false");
  expect(screen.getByLabelText("选用 op2 B").getAttribute("aria-pressed")).toBe("true");
  fireEvent.click(screen.getByLabelText("选用 op2 B"));
  expect(screen.queryByText("导出选曲清单")).toBeNull();
});
