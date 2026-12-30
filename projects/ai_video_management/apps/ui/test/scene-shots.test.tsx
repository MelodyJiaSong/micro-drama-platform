import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { Sidebar } from "../src/components/Sidebar";
import { GlobalWorkflowProvider } from "../src/components/GlobalWorkflowContext";
import { SceneShots } from "../src/components/SceneShots";
import { loadSeriesScene, selectEdition, type SeriesSheet } from "../src/lib/seriesShots";
import { creditText, generationTime, originalTakes, sceneUsage, seconds, shotUsage, takeUsage } from "../src/lib/shotUsage";
import type { CutShot, Take, SceneSheet } from "../src/lib/sceneShots";
import { readBook, selectedNode, withContinuity } from "../src/lib/continuity";
import { filmHref, loadSceneSheet, loadShotIndex, shotsHref, snapshotRoot, type ShotIndex } from "../src/lib/sceneShots";
import type { TreeNode } from "../src/types";

const fetch = vi.hoisted(() => vi.fn());
vi.mock("../src/api", async original => ({
  ...(await original<typeof import("../src/api")>()), fetchFile: fetch,
}));
vi.mock("../src/lib/fileEvents", () => ({ useFileChanges: () => {}, subscribeFileChanges: () => () => {} }));
const drama = "ai_videos/demo";
const episode = drama + "/episodes/ep01";
const film = episode + "/previews/cut";
const root = snapshotRoot(episode);
const sha = "8".repeat(64);
const scenes = ["山谷", "东廊"].map((title,i) => ({
  id:"s"+(i+1), title, count:2, takes:2, used:1, start:i*48, end:(i+1)*48,
}));
const index: ShotIndex = { schema:1, episode, film, name:"一部剧", title:"第一集", version:"1",
  sha, scenes, fps:24, count:4, takes:4 };
const takes: Record<string, Take> = Object.fromEntries(["A","B"].map(id => [id,{
  id, code:id, model:"demo", recorded:"2026-11-01", width:1280, height:720, videoSha:sha,
  video:episode+"/"+id+".mp4", promptPath:episode+"/"+id+".md", text:id+" 的原文 @图片1",
  submit:id, duration:3.016667, generatedSeconds:3, credits:id==="A"?120:60, frames:73, fps:24, group:id, promptSha:sha, usedIn:id==="A"?["st12","st5"]:[],
  refs:[{kind:"image", tag:"@图片1", name:id+" 的参考图", role:"房门", sha, path:episode+"/"+id+".png", snapshot:root+"/"+id+".png"}],
} satisfies Take]));
const shots: CutShot[] = ["st12","st5"].map((id,i) => ({
  id, scene:"s2", title:["迎客","进门"][i], start:48+i*24, end:72+i*24, photo:52+i*24,
  clip:id+".mp4", poster:id+".jpg", notes:[], used:["A"], other:["B"],
  spans:[{take:"A",at:48+i*24,end:72+i*24,time:i,sourceEnd:i+1,frame:i*24,last:i*24+23}], detail:"向右", subtitle:"请进",
  previews:[{label:"预演",source:root,start:i*24,end:i*24+24,clip:root+"/p.mp4",poster:root+"/p.jpg",sha}],
}));
const doc: SceneSheet = {
  schema:1, id:"s2", sha, takes, shots,
  checks:[{title:"同一扇门",description:"核对门框",flag:"",pair:[
    {...shots[0],shot:"st12",ids:["st12"],focus:shots[0].photo},
    {...shots[1],shot:"st5",ids:["st5"],focus:shots[1].photo},
  ]}],
  backgrounds:[{name:"通用东廊",take:"A",ref:0,shots:["st12","st5"],takes:["A"]}],
};
const navigation = { episode, shotScenes:scenes, scenePreviews:[],
  sceneCuts:[{ id:"s1-s2-v3", path:film, title:"正片", pairedAudio:"有声", shotReview:true }] };
const book = JSON.stringify({title:"测试",episode,preview:film,groups:[{
  id:"bg",name:"场景",kind:"background",cards:[{id:"hall",name:"走廊",role:"内景",summary:"",evidence:"",
    images:[{label:"景",path:drama+"/x.jpg"}],sources:[],related:[],shots:[]}],
}]});
const tree: TreeNode = { name:"demo", type:"directory",path:drama,is_drama:true,
  children:[{name:"edit",path:drama+"/edit",type:"directory",children:[]}] };
beforeEach(() => {
  fetch.mockImplementation(async (path:string) => ({ content: JSON.stringify(path.endsWith("index.json") ? index : doc) }));
});
afterEach(() => { cleanup(); fetch.mockReset(); vi.restoreAllMocks(); });

it("links registered Seedance inputs beside the matching scene only", () => {
  const saved = readBook(book,drama,JSON.stringify(navigation));
  saved.inputScenes = ["demo/ep01/ep01_s2", "other/ep01/s1"];
  const nav = withContinuity(tree,{[drama]:saved});
  const pages = nav.children!.find(c=>c.path.endsWith("/shot-review"))!.children!;
  const inputs = pages.filter(node=>selectedNode(node,"/seedance-inputs","?scene=demo/ep01/ep01_s2"));
  expect(inputs.map(node=>node.name)).toEqual(["S2 · Seedance 输入"]);
  expect(inputs[0].lifetime).toBe("persistent");
  expect(pages).toHaveLength(3);
});

it("registers six-module navigation separately from the shot list and selects just the requested scene", () => {
  const saved = readBook(book,drama,JSON.stringify(navigation));
  const nav = withContinuity(tree,{[drama]:saved});
  const pages = nav.children!.find(c=>c.path.endsWith("/shot-review"))!.children!;
  expect(pages.map(p=>p.lifetime)).toEqual(["persistent","persistent"]);
  const deep = new URL(shotsHref(episode,"s2","st5","B"),"http://local/");
  expect(pages.filter(node=>selectedNode(node,deep.pathname,deep.search))).toEqual([pages[1]]);
  expect(pages[1].navigation_href).toBe(shotsHref(episode,"s2"));
  expect(selectedNode(pages[1],deep.pathname,deep.search.replace("ep01","ep02"))).toBe(false);
  const edit = nav.children!.find(c=>c.name==="edit")!.children!;
  const view = new URL(filmHref(index,"s2","st5"),"http://local/");
  expect(edit.filter(p=>selectedNode(p,view.pathname,view.search)).map(p=>p.name)).toEqual(["正片"]);
  expect(edit.filter(p=>selectedNode(p,view.pathname,view.search+"&audio=1")).map(p=>p.name)).toEqual(["有声"]);
  expect(edit[0].navigation_href).toBe("/video-review/episodes/demo/ep01");
  expect(()=>readBook(book,drama,JSON.stringify({...navigation,shotScenes:[scenes[0],scenes[0]]}))).toThrow();
  expect(withContinuity(tree,{[drama]:readBook(book,drama)}).children?.some(n=>n.path.endsWith("/shot-review"))).toBe(false);
});

function mount(link=shotsHref(episode,"s2")) {
  return render(<MemoryRouter initialEntries={[link]}><SceneShots path={episode}/></MemoryRouter>);
}
it("distinguishes persistent scene pages with identical numbers in consecutive episodes",()=>{
  const shotScenes=[...scenes,{part:"ep02",id:"s31",title:"出海"},{part:"ep03",id:"s31",title:"上岸"}];
  const saved=readBook(book,drama,JSON.stringify({...navigation,shotScenes}));
  const nav=withContinuity(tree,{[drama]:saved});
  const pages=nav.children!.filter(c=>c.path.includes("/shot-review/ep")).flatMap(p=>p.children!);
  const link=new URL(shotsHref(episode,"s31","st1","B","ep03","first"),"http://local/");
  expect(pages.map(p=>p.lifetime)).toEqual(["persistent","persistent"]);
  expect(pages.filter(p=>selectedNode(p,link.pathname,link.search)).map(p=>p.name)).toEqual(["S31 · 上岸"]);
  expect(()=>readBook(book,drama,JSON.stringify({...navigation,shotScenes:[{...shotScenes[2],part:"../../"}]}))).toThrow();
});

function seriesFixture() {
  const image=film+"/frame.jpg";
  const receipt={...takes.A,singleShot:"st1",rawPoster:root+"/original_frames/"+sha+".jpg",rawPosterSha:sha};
  const other={...takes.B,rawPoster:receipt.rawPoster,rawPosterSha:sha};
  const board={image,media:"preview",scene:"s31",shot:"st1",start:4,end:7,frames:[{image,t:4}]};
  const first={id:"st1",title:"上岸",board,detail:"向左上岸",subtitle:"",used:["A"],other:["B"],
    clips:[0,48].map(start=>({start,end:start+24,media:"film",image,shot:"s31_st1",ranges:[{take:"A",start,end:start+24}]}))};
  const variant={id:"first",title:"精剪",reviewed:true,checks:["核对水岸方向"],adopted:["A"],
    backgrounds:[{image,name:"水岸",shots:["st1"]}],shots:[first]};
  const page:SeriesSheet={schema:2,episode,name:"一部剧",partTitle:"第三集",id:"s31",part:"ep03",title:"上岸",revision:sha,fps:24,
    takes:{A:receipt,B:other}, media:{
      film:{path:film,title:"正片",sha,video:film+"/cut.mp4"},
      preview:{path:film,title:"分镜",sha,audio:film+"/mix.m4a"},
    },variants:[variant,{...variant,id:"board",title:"预演",reviewed:false,adopted:[],
      shots:[{...first,clips:[],used:[],other:[]}]}]};
  const entry={id:page.id,title:page.title,part:page.part,count:1,revision:sha};
  const manifest={schema:2,episode,scenes:[entry,{...entry,part:"ep02"}]};
  fetch.mockImplementation(async(path:string)=>({content:JSON.stringify(path.endsWith("index.json")?index:
    path.endsWith("series.json")?manifest:page)}));
  return page;
}
it("uses actual output frames across two insertions, opens the paid original and keeps the storyboard unbilled",async()=>{
  seriesFixture();
  mount(shotsHref(episode,"s31","st1",undefined,"ep03"));
  expect(await screen.findByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","A");
  expect(document.querySelector(".ss-input-list .ss-used")).toHaveTextContent("3");
  expect(document.querySelector(".ss-output")).toHaveTextContent("2 秒");
  expect(document.querySelector(".ss-counts")).toHaveTextContent("本镜扣费 1 次共 120 积分本版未用 0 积分");
  fireEvent.click(document.querySelector('[data-receipt="B"]')!);
  expect(screen.getByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","B");
  expect(document.querySelector(".ss-input-list .ss-used")).toHaveAttribute("data-version","A");
  fireEvent.change(screen.getByLabelText("核对版本"),{target:{value:"board"}});
  expect(screen.getByLabelText("分镜预览")).toHaveAttribute("src",expect.stringContaining("#t=4,7"));
  expect(screen.queryByLabelText("Seedance 原始视频")).toBeNull();
  expect(document.querySelector(".ss-output")).toBeNull();
  expect(document.querySelector(".ss-unused")).toBeNull();
  expect(document.querySelector(".ss-counts")).toHaveTextContent("尚未剪辑");
  expect(document.querySelector(".ss-check")).toHaveTextContent("核对水岸方向");
});
it("shows the confirmed original even before a cut exists and never marks that video as adopted",async()=>{
  const page=seriesFixture();
  page.variants[1].shots[0].other=["B"];
  mount(shotsHref(episode,"s31","st1",undefined,"ep03","board"));
  await screen.findByLabelText("Seedance 原始视频");
  expect(document.querySelector(".ss-equation")).toHaveTextContent("3");
  expect(document.querySelector(".ss-counts")).toHaveTextContent("原片扣费 1 次共 60 积分尚未剪辑");
  expect(document.querySelector(".ss-output,.ss-durations .ss-used,.ss-unused")).toBeNull();
  const unrelated=originalTakes({id:"st1",used:[],other:["B"]},takes);
  expect(unrelated.sourceBills).toEqual([]);
});
it("rejects ambiguous episodes and edited or misplaced originals without carrying usage across editions",async()=>{
  const page=seriesFixture();
  await expect(loadSeriesScene(episode,"s31")).rejects.toThrow("多集");
  const data=await loadSeriesScene(episode,"s31","ep03");
  expect(selectEdition(data)?.takes.A.usedIn).toEqual(["st1"]);
  expect(selectEdition(data,"board")?.takes).toEqual({});
  expect(selectEdition(data,"missing")).toBeUndefined();
  expect(data.takes.A.usedIn).toEqual(["st12","st5"]);
  page.takes.A.video=root+"/cut.mp4";
  await expect(loadSeriesScene(episode,"s31","ep03")).rejects.toThrow("不符");
  page.takes.A.video=takes.A.video;
  page.variants[0].shots[0].clips[0].ranges[0].end=30;
  await expect(loadSeriesScene(episode,"s31","ep03")).rejects.toThrow("不符");
});
it("loads one scene in edit order, with independent shot sections and scene information outside the list",async()=>{
  const fixture={...doc,takes:{...takes,B:{...takes.B,singleShot:"st5"}}};
  fetch.mockImplementation(async (path:string)=>({content:JSON.stringify(path.endsWith("index.json")?index:fixture)}));
  mount();
  const list=await screen.findByRole("region",{name:"镜头列表"});
  const other=screen.getByRole("complementary",{name:"本场资料"});
  expect(list).not.toContainElement(other);
  expect(within(other).getByText("通用东廊")).toBeVisible();
  expect(within(other).getByText("同一扇门")).toBeVisible();
  expect(screen.queryByText("山谷")).toBeNull();
  expect(fetch.mock.calls.map(args=>args[0])).toEqual([root+"/index.json",root+"/"+sha.slice(0,12)+"/s2.json"]);
  const rows=within(list).getAllByRole("listitem");
  expect(within(list).getByRole("heading",{level:2})).toHaveTextContent("2 镜 · 正片 2.00 秒");
  expect(list.querySelector(".ss-count-help summary")).toHaveTextContent("查看本场全部原片");
  expect(list.querySelector(".ss-count-help")).toHaveTextContent("本场可查看 2 条原片，剪入 1 条。按提交编号去重，共 180 积分，本版未用 60 积分");
  expect(rows[0].querySelector(".ss-cut-review")).not.toHaveAttribute("open");
  expect(list).not.toHaveTextContent(/单独生成|组内|单镜|借用/);
  for (const row of rows) {
    expect(row.querySelector(".ss-output")).toHaveTextContent("→ 1 秒");
    expect(row.querySelector(".ss-used")).toHaveAttribute("data-source","A");
  }
  expect(rows[0].querySelector(".ss-counts")).toHaveTextContent("原片扣费 1 次共 120 积分同笔只计一次");
  expect(rows[1].querySelector(".ss-counts")).toHaveTextContent("本镜扣费 1 次共 60 积分本版未用 60 积分");
  expect(rows.map(r=>r.dataset.shot)).toEqual(["st12","st5"]);
  expect(rows[0].querySelectorAll("video")).toHaveLength(1);
  expect(rows[0].querySelectorAll(".ss-players video")).toHaveLength(0);
  fireEvent.click(rows[0].querySelector(".ss-cut-review summary")!);
  await within(rows[0]).findByLabelText("正片视频");
  expect(rows[0].querySelectorAll(".ss-players video")).toHaveLength(2);
  expect(rows[0].querySelector(".ss-shared")).toHaveTextContent("2 镜共剪入 2.00 秒");
  expect(rows[0].querySelector(".ss-usage tbody td:nth-child(3)")).toHaveTextContent("120 积分");
  expect(rows[1].querySelectorAll("video")).toHaveLength(0);
  fireEvent.click(within(rows[1]).getByRole("button",{name:/ST5.*进门/}));
  expect(list.querySelectorAll(".ss-row.is-open")).toHaveLength(2);
  for (const label of ["生成提示词","参考输入"]) {
    const details=rows[1].querySelector("details[aria-label='"+label+"']")!;
    expect(details).not.toHaveAttribute("open");
    fireEvent.click(details.querySelector("summary")!);
  }
  fireEvent.click(rows[1].querySelector('button[data-take="B"]')!);
  expect(rows[0].querySelector(".ss-raw video")).toHaveAttribute("data-take","A");
  expect(within(rows[1]).getByText(/未剪入本镜/)).toBeVisible();
  expect(rows[1].querySelector(".ss-input-list")).toHaveTextContent("3");
  expect(rows[1].querySelector(".ss-used")).toHaveAttribute("data-source","A");
  expect(rows[1].querySelector(".ss-original-actions")).toHaveTextContent("3 秒 · 60 积分");
  expect(rows[1].querySelector(".ss-prompt")).toHaveTextContent("B 的原文 @图片1");
  expect(within(rows[1]).getByAltText("B 的参考图")).toBeVisible();
  expect(rows[1].querySelector("details[aria-label='生成提示词']")).toHaveAttribute("open");
  fireEvent.click(screen.getByRole("button",{name:"全部收起"}));
  expect(list.querySelectorAll("video")).toHaveLength(0);
  fireEvent.change(screen.getByRole("searchbox"),{target:{value:"5"}});
  expect(within(list).getAllByRole("listitem")).toHaveLength(1);
  expect(other).toBeVisible();
});
it("opens a deep link on exactly one specified shot and follows its cut key",async()=>{
  mount(shotsHref(episode,"s2","st5","B"));
  expect(await screen.findByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","B");
  expect(screen.queryByLabelText("正片视频")).toBeNull();
  fireEvent.click(screen.getByText("预览与正片对照"));
  expect(await screen.findByRole("link",{name:/在正片中看/})).toHaveAttribute("href",filmHref(index,"s2","st5"));
  expect(screen.getByRole("button",{name:/ST12.*迎客/})).toHaveAttribute("aria-expanded","false");
});
it("shows one ordered history across all original videos with a separate player selection",async()=>{
  const original={...takes.B,singleShot:"st5",duration:4.016667,generatedSeconds:4,credits:80,
    rawPoster:root+"/original_frames/"+sha+".jpg",rawPosterSha:sha};
  const sheet={...doc,takes:{A:takes.A,B:original}};
  fetch.mockImplementation(async (path:string)=>({content:JSON.stringify(path.endsWith("index.json")?index:sheet)}));
  mount(shotsHref(episode,"s2","st5","B"));
  const raw=await screen.findByLabelText("Seedance 原始视频") as HTMLVideoElement;
  expect(raw).toHaveAttribute("data-take","B");
  expect(new URL(raw.src).searchParams.get("path")).toBe(episode+"/B.mp4");
  expect(new URL(raw.poster).searchParams.get("path")).toBe(original.rawPoster);
  expect(screen.getByRole("link",{name:"下载原片"})).toHaveAttribute("href",raw.getAttribute("src"));
  expect(document.querySelector(".is-open .ss-equation")).toHaveTextContent("4 → 1 秒");
  expect(document.querySelector(".is-open .ss-adopted-sources")).toHaveTextContent("剪入原片3 秒 · 120 积分");
  expect(document.querySelector(".is-open .ss-used")).toHaveAttribute("data-source","A");
  expect(screen.queryByLabelText("正片视频")).toBeNull();
  expect(screen.queryByLabelText("预览视频")).toBeNull();
  expect(document.querySelector(".ss-prompt")).toHaveTextContent("B 的原文");
  expect(screen.getByRole("button",{name:"上一条原片"})).toBeDisabled();
  fireEvent.click(screen.getByRole("button",{name:"下一条原片"}));
  const group=screen.getByLabelText("Seedance 原始视频") as HTMLVideoElement;
  expect(group).not.toBe(raw);
  fireEvent.loadedMetadata(group);
  expect(group.currentTime).toBe(0);
  expect(new URL(group.src).searchParams.get("path")).toBe(episode+"/A.mp4");
  expect(document.querySelector(".ss-prompt")).toHaveTextContent("A 的原文");
  expect(screen.getByRole("button",{name:"下一条原片"})).toBeDisabled();
  fireEvent.click(screen.getByRole("button",{name:"上一条原片"}));
  expect(screen.getByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","B");
  expect(document.querySelector(".is-open .ss-output")).toHaveTextContent("→ 1 秒");
  expect(document.querySelector(".is-open .ss-counts")).toHaveTextContent("本镜扣费 1 次共 80 积分本版未用 80 积分");
});
it("orders single-shot originals by actual capture time and keeps all related raw sources",()=>{
  const db={A:takes.A,B:{...takes.B,singleShot:"st5",recorded:"2026-12-25T10:42:39"},
    C:{...takes.B,id:"C",singleShot:"st5",submit:"C",recorded:"2026-12-25T08:10:11+00:00"}};
  const sources=originalTakes({...shots[1],other:["B","C"]},db);
  expect(sources.billed.map(t=>t.id)).toEqual(["B","C"]);
  expect(sources.external.map(t=>t.id)).toEqual(["A"]);
  expect(sources.first?.id).toBe("C");
  const alsoUsed=originalTakes(shots[1],{...db,B:{...db.B,inFilm:true}});
  expect(alsoUsed.unusedCredits).toBe(0);
  expect(originalTakes(shots[0],db).first?.id).toBe("A");
});
it("counts three positive shot receipts even with seven related originals and a free retry",()=>{
  const batch=Object.fromEntries([8,9,4,10,10,7,7,20,20,20,5].map((n,i)=>{
    const id="k"+i;
    return [id,{...takes.A,id,submit:id,singleShot:i<3||i===10?"st1":undefined,
      recorded:"2026-12-"+(10+i),generatedSeconds:n,credits:i===10?0:n*20,usedIn:i===9?["st1"]:[]}];
  }));
  const original=originalTakes({id:"st1",used:["k9"],other:Object.keys(batch).filter(k=>k!=="k9")},batch);
  expect(original.billed.map(t=>t.generatedSeconds)).toEqual([8,9,4]);
  expect(original.credits).toBe(420);
  expect(original.unusedCredits).toBe(420);
  expect(original.external.map(t=>t.id)).toEqual(["k9"]);
  expect(originalTakes({id:"st1",used:[],other:["k0","k0"]},batch).credits).toBe(160);
  expect(originalTakes({id:"st2",used:["k0"],other:[]},batch).credits).toBe(0);
});
it("preserves 5+5+6+7 → 3 and the third submission when playing another version",async()=>{
  const batch=Object.fromEntries([5,5,6,7].map((n,i)=>{
    const id="v"+i;
    return [id,{...takes.A,id,submit:id,singleShot:"st5",recorded:"2026-11-0"+(i+1),
      duration:n+.0167,generatedSeconds:n,usedIn:i===2?["st5"]:[],video:episode+"/"+id+".mp4"}];
  }));
  const shot={...shots[1],end:144,used:["v2"],other:["v3","v0","v1"],
    spans:[{...shots[1].spans[0],take:"v2",end:144,sourceEnd:4}]};
  const data={...doc,takes:{...takes,...batch},shots:[shots[0],shot]};
  fetch.mockImplementation(async(path:string)=>({content:JSON.stringify(path.endsWith("index.json")?index:data)}));
  mount();
  const row=(await screen.findByRole("button",{name:/ST5.*进门/})).closest("li")!;
  const history=row.querySelector(".ss-durations")!;
  expect(history).toHaveTextContent("5+5+6+7 → 3 秒");
  expect(row.querySelector(".ss-counts")).toHaveTextContent("本镜扣费 4 次共 480 积分本版未用 360 积分");
  expect(Array.from(history.querySelectorAll(".ss-used"),e=>e.textContent)).toEqual(["6"]);
  fireEvent.click(history.querySelector('[data-version="v3"]')!);
  expect(await within(row).findByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","v3");
  expect(history).toHaveTextContent("5+5+6+7 → 3 秒");
  expect(history.querySelector(".ss-used")).toHaveAttribute("data-version","v2");
  fireEvent.click(history.querySelector(".ss-used")!);
  expect(within(row).getByLabelText("Seedance 原始视频")).toHaveAttribute("data-take","v2");
});
it("keeps the shared video and its credit receipt selected when jumping to a two-source shot",async()=>{
  const target = {...shots[1],used:["B","A"],other:[],spans:[
    {...shots[1].spans[0],take:"B",end:84,sourceEnd:1.5,last:35},
    {...shots[1].spans[0],at:84,time:1.5,frame:36},
  ]};
  const edited = {...doc,takes:{A:takes.A,B:{...takes.B,usedIn:["st5"]}},shots:[shots[0],target]};
  fetch.mockImplementation(async (path:string) => ({
    content:JSON.stringify(path.endsWith("index.json")?{...index,scenes:[scenes[0],{...scenes[1],used:2}]}:edited)
  }));
  mount();
  fireEvent.click(await screen.findByText("预览与正片对照"));
  fireEvent.click(await screen.findByRole("button",{name:"ST5 · 0.50 秒"}));
  const entry=screen.getByRole("region",{name:"镜头列表"}).querySelector("li[data-shot='st5']")!;
  expect(entry.querySelector(".ss-raw video")).toHaveAttribute("data-take","A");
  expect(entry.querySelector(".ss-original-actions")).toHaveTextContent("3 秒");
  expect(entry.querySelectorAll(".ss-insert")).toHaveLength(2);
  expect(entry.querySelector(".ss-counts")).toHaveTextContent("原片扣费 2 次共 180 积分");
  expect(entry.querySelector(".ss-equation")).toHaveTextContent("3+3 → 1 秒");
  expect(entry.querySelector(".ss-output")).toHaveTextContent("→ 1 秒");
  expect(entry.querySelector(".ss-cut-review summary")).toHaveTextContent("正片 1.00 秒");
});
it.each([
  [20,800,26,37,"1.08","1.54"],
  [11,220,49,81,"2.04","3.38"],
] as const)("shows the %i-second source on both ST28 and ST29 with a single debit",
async(duration,credits,frames1,frames2,out1,out2)=>{
  const ids=["st28","st29"];
  const source={...takes.A,submit:"one-receipt",generatedSeconds:duration,duration,credits,usedIn:ids};
  const rows=shots.map((s,i)=>{
    const start=i?frames1:0;
    const end=start+(i?frames2:frames1);
    return {...s,id:ids[i],start,end,other:[],spans:[{...s.spans[0],at:start,end,time:start/24,sourceEnd:end/24}]};
  });
  const sheet={...doc,shots:rows,takes:{A:source},
    backgrounds:[{...doc.backgrounds[0],shots:ids}],
    checks:[{...doc.checks[0],pair:doc.checks[0].pair.map((c,i)=>({...c,ids:[ids[i]]}))}]};
  fetch.mockImplementation(async (path:string)=>({content:JSON.stringify(path.endsWith("index.json")?index:sheet)}));
  mount();
  await screen.findByLabelText("Seedance 原始视频");
  for (const [i,id] of ids.entries()) {
    const line=document.querySelector('li[data-shot="'+id+'"]')!;
    expect(line.querySelector(".ss-equation")).toHaveTextContent(duration+" → "+[out1,out2][i]+" 秒");
    expect(line.querySelector(".ss-used[data-source=A]")).toHaveTextContent(String(duration));
    expect(line.querySelector(".ss-counts")).toHaveTextContent("原片扣费 1 次共 "+credits+" 积分同笔只计一次");
    expect(line.querySelector("[data-version]")).toBeNull();
    fireEvent.click(line.querySelector(".ss-used[data-source=A]")!);
    expect(line.querySelector(".ss-original-actions")).toHaveTextContent(duration+" 秒 · "+credits+" 积分");
    expect(line.querySelector(".ss-raw video")).toHaveAttribute("data-take","A");
  }
  expect(sceneUsage(sheet)).toMatchObject({total:1,used:1,credits,unusedCredits:0});
  expect(document.querySelectorAll(".ss-ledger button")).toHaveLength(1);
});
it("rejects mixed cut hashes, escaped paths and cross-scene footage instead of loading it",async()=>{
  await expect(loadShotIndex("ai_videos/../episodes/ep01")).rejects.toThrow();
  await expect(loadSceneSheet(index,"s8")).rejects.toThrow();
  expect(fetch).not.toHaveBeenCalled();
  for (const value of [{...doc,sha:"4".repeat(64)}, {...doc,shots:[shots[0],{...shots[1],scene:"s4"}]},
    {...doc,takes:{...takes,A:{...takes.A,video:root+"/edit.mp4"}}},
    {...doc,takes:{...takes,A:{...takes.A,rawPoster:root+"/poster.jpg",rawPosterSha:sha}}},
    {...doc,shots:[shots[0],{...shots[1],clip:"../test.mp4"}]}]) {
    fetch.mockResolvedValueOnce({content:JSON.stringify(value)});
    await expect(loadSceneSheet(index,"s2")).rejects.toThrow();
  }
});

it("counts distinct submissions, with shared group history separate from single-shot jobs",()=>{
  const db = Object.fromEntries(Array.from({length:12},(_,i)=>["v"+i,{
    ...takes.A,id:"v"+i,code:i<7?"g1":"g2",submit:"receipt"+i,duration:20.016667,generatedSeconds:20,credits:i?400:800,usedIn:i?[]:["st1","st26"],
  }])) as Record<string,Take>;
  db.duplicate = {...db.v1,id:"duplicate"};
  const shot={...shots[0],id:"st26",used:["v0"],other:Object.keys(db).slice(1),start:67,end:153,
    spans:[{take:"v0",at:67,end:153,time:2.8,sourceEnd:6.383333,frame:67,last:152}]} as CutShot;
  const x=shotUsage(shot,db,24);
  expect(x).toMatchObject({single:0,grouped:12,borrowed:0,used:1,groupSummary:"G1 7 个、G2 5 个"});
  expect(x.before.map(generationTime)).toEqual(["20 秒"]);
  expect(x.groupedCredits).toBe(5200);
  expect(seconds(x.after)).toBe("3.58 秒");
  expect(sceneUsage({...doc,takes:db,shots:[shot,{...shot,id:"st1"}]}))
    .toEqual({total:12,single:0,used:1,generatedSeconds:240,credits:5200,usedCredits:800,unusedCredits:4400});
});
it("uses the integer generation receipt, not the media duration or bounds of the retained intervals",()=>{
  const shot={...shots[0],start:0,end:126,spans:[
    {take:"A",at:0,end:17,time:0,sourceEnd:0.716667,frame:0,last:16},
    {take:"A",at:17,end:51,time:2.633333,sourceEnd:4.05,frame:63,last:96},
    {take:"A",at:51,end:126,time:6.05,sourceEnd:9.166667,frame:145,last:219},
  ]} as CutShot;
  const db:Record<string,Take>={A:{...takes.A,duration:11.016667,generatedSeconds:11},B:{...takes.B,singleShot:"st12"}};
  const x=shotUsage(shot,db,24);
  expect(x).toMatchObject({single:1,grouped:1,used:1});
  expect(x.before.map(generationTime)).toEqual(["11 秒"]);
  expect(seconds(x.after)).toBe("5.25 秒");
  db.A.singleShot="st12";
  db.A.usedIn=["st12"];
  expect(shotUsage(shot,db,24).before.map(generationTime)).toEqual(["11 秒"]);
  expect(takeUsage({...doc,takes:db,shots:[shot]},db.A,24).after).toBe(5.25);
});
it("preserves the duration after retiming a multi-take edit and never adds a composited layer twice",()=>{
  const shot={...shots[0],start:0,end:66,used:["A","B","C"],other:[],spans:[
    {take:"A",at:0,end:34,time:7.966667,sourceEnd:9.016667,frame:191,last:216},
    {take:"B",at:34,end:66,time:3.716667,sourceEnd:5.05,frame:89,last:120},
    {take:"C",at:0,end:66,time:0,sourceEnd:2,frame:0,last:47,layer:"背景"},
  ]} as CutShot;
  const db={A:{...takes.A,duration:9.016667,generatedSeconds:9,credits:360},B:{...takes.B,duration:12.016667,generatedSeconds:12,credits:240},
    C:{...takes.B,id:"C",submit:"C",singleShot:"st5"}};
  const u=shotUsage(shot,db,24);
  expect(u.borrowed).toBe(1);
  expect(u.before.map(generationTime)).toEqual(["9 秒","12 秒"]);
  expect(u.before.map(t=>t.credits)).toEqual([360,240]);
  expect(u.parts.map(p=>p.retimed)).toEqual([true,false,false]);
  expect(u.parts[0].ranges[0].end).toBe(9);
  expect(seconds(u.after)).toBe("2.75 秒");
  expect(u.parts.map(p=>seconds(p.after))).toEqual(["1.42 秒","1.33 秒","0.00 秒"]);
});
it("keeps missing credit records separate from free takes and rejects invalid amounts",async()=>{
  const fromReceipt=sceneUsage({...doc,takes:{...takes,B:{...takes.B,credits:undefined}}});
  expect(creditText(fromReceipt.credits)).toBe("积分未记录");
  expect(creditText(fromReceipt.usedCredits)).toBe("120 积分");
  expect(creditText(0)).toBe("0 积分");
  expect(creditText(23100)).toBe("23,100 积分");
  for (const credits of [-1,3.14,"60",null]) {
    fetch.mockResolvedValueOnce({content:JSON.stringify({...doc,takes:{...takes,A:{...takes.A,credits}}})});
    await expect(loadSceneSheet(index,"s2")).rejects.toThrow();
  }
});
it("never invents an original generation time by rounding a media stream duration",async()=>{
  for (const generatedSeconds of [3.016667,0,-1,undefined]) {
    const bad={...doc,takes:{...takes,A:{...takes.A,generatedSeconds}}};
    fetch.mockResolvedValueOnce({content:JSON.stringify(bad)});
    await expect(loadSceneSheet(index,"s2")).rejects.toThrow();
  }
});
it("refuses a source interval outside the original or a gap in the edited timeline",async()=>{
  for (const changed of [{sourceEnd:4},{at:49},{end:71}]) {
    const bad={...shots[0],spans:[{...shots[0].spans[0],...changed}]};
    fetch.mockResolvedValueOnce({content:JSON.stringify({...doc,shots:[bad,shots[1]]})});
    await expect(loadSceneSheet(index,"s2")).rejects.toThrow();
  }
});
it("resolves permanent pages from the actual left navigation and keeps unregistered trials transient", async () => {
  const saved = readBook(book,drama,JSON.stringify(navigation));
  const nav = withContinuity(tree,{[drama]:saved});
  const onPageLifetime = vi.fn();
  const setup = (url:string) => render(<MemoryRouter initialEntries={[url]}><GlobalWorkflowProvider>
    <Sidebar tree={nav} currentPath="" onSelect={vi.fn()} onPageLifetime={onPageLifetime}/>
  </GlobalWorkflowProvider></MemoryRouter>);
  const pane = setup(shotsHref(episode,"s2","st5")+"&check=st12_st5");
  expect(await screen.findByRole("treeitem",{name:/S2 · 东廊/,selected:true})).toHaveAttribute("data-page-lifetime","permanent");
  expect(onPageLifetime).toHaveBeenLastCalledWith("permanent");
  pane.unmount();
  setup("/episode-preview?path="+episode+"/previews/tmp_test");
  expect(onPageLifetime).toHaveBeenLastCalledWith("transient");
  expect(screen.queryByRole("button",{name:"返回首页"})).toBeNull();
  fireEvent.click(screen.getByText("demo"));
  expect(onPageLifetime).toHaveBeenLastCalledWith("permanent");
});

it("opens a saved comparison on one scene and jumps back to the shot list",async()=>{
  const showModal=vi.fn(function(this:HTMLDialogElement){this.setAttribute("open","");});
  const close=vi.fn(function(this:HTMLDialogElement){this.removeAttribute("open");});
  Object.defineProperties(HTMLDialogElement.prototype,{
    showModal:{value:showModal,configurable:true},close:{value:close,configurable:true},
  });
  vi.spyOn(HTMLMediaElement.prototype,"pause").mockImplementation(()=>{});
  mount(shotsHref(episode,"s2")+"&check=st12_st5");
  const dialog=await screen.findByRole("dialog",{name:"镜头对照"});
  expect(dialog).toHaveAttribute("data-page-lifetime","transient");
  expect(dialog.querySelectorAll("video")).toHaveLength(2);
  fireEvent.click(within(dialog).getByRole("button",{name:"定位关键帧"}));
  const video=dialog.querySelector("video")!;
  expect(video.currentTime).toBeCloseTo(4.3/24,4);
  fireEvent.click(within(dialog).getByRole("button",{name:"两边同时下一帧"}));
  expect(video.currentTime).toBeCloseTo(5.3/24,4);
  fireEvent.click(within(dialog).getByRole("button",{name:"ST5"}));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(screen.getByRole("button",{name:/ST5.*进门/})).toHaveAttribute("aria-expanded","true");
});

it("uses one permanent entry per locally numbered scene even without a batch", () => {
  const saved=readBook(book,drama,JSON.stringify({...navigation,shotScenes:[
    {id:"s1",sourceScene:"s1",title:"序幕"},
    {id:"s1",part:"ep03",sourceScene:"s31",title:"登岛"}
  ]}));
  saved.inputScenes=["demo/ep01/ep03_s1"];
  const nav=withContinuity(tree,{[drama]:saved});
  const pages=nav.children!.filter(node=>node.path.includes("/shot-review")).flatMap(n=>n.children!);
  expect(pages.map(p=>p.navigation_href)).toEqual([
    "/seedance-inputs?scene=demo%2Fep01%2Fep01_s1",
    "/seedance-inputs?scene=demo%2Fep01%2Fep03_s1"
  ]);
  expect(pages.every(p=>p.lifetime==="persistent")).toBe(true);
});
