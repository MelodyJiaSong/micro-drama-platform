import {cleanup,render} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import {afterEach,beforeEach,expect,it,vi} from "vitest";
import type {AssetCatalog,Continuity} from "../src/lib/continuity";
import {ProductionCards} from "../src/components/ProductionCards";

beforeEach(()=>vi.stubGlobal("fetch",vi.fn(()=>new Promise(()=>{}))));
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
function fixture(site:string,instance:string,drama="ai_videos/xianjian_retake"){
  const card={id:"palace",name:"正殿",role:"环境",related:[],sources:[{path:"game.png",label:"实机帧"}],
    images:[{path:"legacy.png",label:"旧主图"}],plans:[{path:"oldplan.png",label:"旧平面图"}],shots:[]};
  const group={id:"test",kind:"background",cards:[card],title:"场景"};
  const book={groups:[group]} as unknown as Continuity;
  const catalog={drama:drama.slice(10),schemaVersion:"drama-assets/v2",categories:{},
    sites:[{id:site,instances:[{id:instance||site,areas:[{id:"hall",cards:[{...card,deck:"test"}]}]}]}],
    tree:{passages:[],nodes:{[site]:{title:"地点",site,parent:null},
      room:{title:"正殿",site,area:"hall",parent:site}}}} as unknown as AssetCatalog;
  return render(<MemoryRouter initialEntries={["/drama?deck=test&id=palace"+(instance?"&instance="+instance:"")]}>
    <ProductionCards book={book} drama={drama} catalog={catalog}/></MemoryRouter>);
}
it.each(["shuiyue","shuiyue_after","shuiyue_wedding",""])("不在加载期间闪现旧主图或关联镜头 %s",instance=>{
  const ui=fixture("shuiyue",instance);
  expect(ui.queryByAltText("旧主图")).toBeNull();
  expect(ui.queryByAltText("旧平面图")).toBeNull();
  expect(ui.queryByText(/关联分镜|关联镜头|暂未入镜/)).toBeNull();
  if (instance) expect(ui.getByAltText("实机帧")).toBeTruthy();
  else {
    expect(ui.getByRole("alert")).toHaveTextContent("未找到匹配的实例和机位");
    expect(fetch).not.toHaveBeenCalled();
  }
});
it("所有剧和所有地点都只以登记机位为准",()=>{
  for(const [site,drama] of [["shuiyue","ai_videos/demo"],["other","ai_videos/xianjian_retake"]]){
    const ui=fixture(site,site,drama);
    expect(ui.queryByAltText("旧主图")).toBeNull();
    expect(ui.queryByAltText("旧平面图")).toBeNull();
    cleanup();
  }
});
