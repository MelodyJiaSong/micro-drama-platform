import {cleanup,render,screen,waitFor} from "@testing-library/react";
import {MemoryRouter,useLocation} from "react-router-dom";
import {afterEach,expect,it,vi} from "vitest";
import AssetLibrary from "../src/components/AssetLibrary";
import {publicTree, type PublicCatalog} from "../src/lib/publicAssets";
import {registryHref, spaceHref, placeHref} from "../src/lib/continuity";

afterEach(()=>{cleanup();vi.unstubAllGlobals();});
const slots = ["card","portrait","expressions","voice","views"];
const assets=slots.map(slot=>({id:slot,slot,title:"甲",category:"角色",subject:"c1",
  path:"ai_videos/demo/"+slot+".png",kind:"image",sha256:"ab".repeat(32),fileState:"ready"}));
const pack={id:"c1_a",character:"甲",characterId:"c1",stage:"青年",costume:"长衫",version:"01",
  status:"pending",missing:["待签核"],...Object.fromEntries(slots.map(id=>[id,{id}]))};
const data={schemaVersion:"drama-assets/v2",drama:"demo",dramas:["demo"],packages:[pack],
  assets:[...assets,{...assets[0],category:"背景",id:"proj",path:"ai_videos/demo/inn.blend"}],
  buildings:{rain:{site:"inn"}},environments:{hall:{instance:"rain",blender:{id:"proj"},views:{}}}};
function Location(){const loc=useLocation();return <output data-testid="url">{loc.pathname+loc.search}</output>}
function open(url:string,body:unknown=data){
  vi.stubGlobal("fetch",vi.fn(async()=>Response.json(body)));
  return render(<MemoryRouter initialEntries={[url]}><AssetLibrary/><Location/></MemoryRouter>);
}
it("人物直接使用完整登记包，背景转到同剧的空间树",async()=>{
  const ui=open(registryHref("ai_videos/demo","角色","c1","c1_a"));
  expect(await screen.findByText(/青年 · 长衫 · 01/)).toBeTruthy();
  expect(ui.container.querySelectorAll(".asset-main figure")).toHaveLength(5);
  expect(screen.getByText(/仅供核对/)).toBeTruthy();
  expect(ui.container.querySelector(".asset-lib aside, .asset-lib nav")).toBeNull();
  ui.unmount();
  open(registryHref("ai_videos/demo","背景"));
  await waitFor(()=>expect(screen.getByTestId("url").textContent).toEqual(placeHref("ai_videos/demo")));
});
it.each(["?category=背景","?asset=proj"])
("同剧入口不产生另一套背景列表 %s",async query=>{
  open("/asset-library?drama=demo&"+query.slice(1));
  const target=query.includes("proj")?spaceHref("ai_videos/demo","inn","rain"):placeHref("ai_videos/demo");
  await waitFor(()=>expect(screen.getByTestId("url").textContent).toEqual(target));
  expect(screen.queryByText(/全部环境主页/)).toBeNull();
});
it.each(["subject=no","subject=c1&pack=missing"])("拒绝错误主体和版本 %s", async search=>{
  const ui=open("/asset-library?drama=demo&"+search);
  expect(await screen.findByText(/未找到对应资产或版本/)).toBeTruthy();
  expect(ui.container.querySelector("figure")).toBeNull();
});
it.each(["old", "other"])("只展示本剧现行登记 %s",async mode=>{
  open("/asset-library?drama=demo", mode==="old"?{...data,schemaVersion:"drama-assets/v1"}:{...data,drama:"wrong"});
  expect(await screen.findByRole("alert")).toHaveTextContent("归属不符");
  expect(screen.queryByText(/长衫/)).toBeNull();
});
it("公共资产只使用其独立的现行目录",()=>{
  const tree=publicTree({items:[{category:"外景",name:"山门",id:"gate"}],legacy:[{name:"历史资料"}]} as unknown as PublicCatalog);
  const env=tree.children?.find(group=>group.name==="环境资产");
  expect(env?.children?.map(row=>[row.name,row.navigation_href])).toEqual([["山门","/public-assets?id=gate"]]);
  expect(JSON.stringify(tree)).not.toMatch(/历史资料|\/assets\?/);
});

it("错误背景主体不换页，不猜测地点",async()=>{
  open("/asset-library?drama=demo&category=背景&subject=unknown");
  expect(screen.getByRole("alert")).toHaveTextContent("地点与实例");
  expect(screen.getByTestId("url")).toHaveTextContent("subject=unknown");
});

it("镜头页只请求选中条目的原件，其他镜头只用于搜索",async()=>{
  const href=registryHref("ai_videos/demo","镜头","ep04_s1_st1");
  const shot={...assets[0],category:"镜头",subject:"ep04_s1_st1",title:"前殿"};
  const ui=open(href,{...data,assets:[shot],shotIndex:[shot,{subject:"ep04_s1_st2",title:"后殿",path:"hall.png"}]});
  expect(await screen.findByRole("heading",{name:/前殿/})).toBeTruthy();
  expect(vi.mocked(fetch).mock.calls[0][0]).toBe("/api"+href);
  expect(ui.container.querySelector("aside")).toBeNull();
  expect(ui.container.querySelectorAll("figure")).toHaveLength(1);
});
