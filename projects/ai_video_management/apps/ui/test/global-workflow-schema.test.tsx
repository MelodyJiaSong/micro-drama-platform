import {cleanup,render,screen,waitFor} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import {afterEach,expect,it,vi} from "vitest";
import {GlobalWorkflowSourcePage} from "../src/components/GlobalWorkflowPage";
import {globalSourceUrl} from "../src/lib/globalWorkflow";

afterEach(()=>{cleanup();vi.unstubAllGlobals(); vi.restoreAllMocks();});
it("preserves schema text and scrolls to the requested definition", async()=>{
  const id="repo:tools/schemas/drama-assets.schema.json";
  const content=JSON.stringify({$defs:{Asset:{type:"object"},Environment:{properties:{key:{type:"string"}}}}},null,2);
  const source={id,group:"tools",status:"available",title:"资产",scope:"repo",path:id.slice(5),view:"schema",format:"json",content};
  vi.stubGlobal("fetch",vi.fn(async()=>Response.json(source)));
  const scrolled:string[]=[];
  const previous=HTMLElement.prototype.scrollIntoView;
  HTMLElement.prototype.scrollIntoView=function(){scrolled.push(this.id)};
  try {
    const ui=render(<MemoryRouter initialEntries={[globalSourceUrl(id)+"#def-Environment"]}>
      <GlobalWorkflowSourcePage/></MemoryRouter>);
    const link=await screen.findByRole("link",{name:"Environment"});
    expect(link.getAttribute("href")).toBe(globalSourceUrl(id)+"#def-Environment");
    expect(ui.container.querySelector("pre")?.textContent).toBe(content);
    await waitFor(()=>expect(scrolled).toContain("def-Environment"));
  } finally { HTMLElement.prototype.scrollIntoView=previous; }
});
