import { matchingSpaces, spacePose, stateChain, shotUrl, verifySpaces, type SpaceGraph, type SpaceNode } from "../src/lib/publicSpaces";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { createHash } from "node:crypto";
import { fetchFile } from "../src/api";
import PublicAssetBook, { bookMedia, chapterAnchor } from "../src/components/PublicAssetBook";
import {
  readPublication, PUBLIC_DIR, PUBLIC_INDEX, PUBLIC_RECORDS, loadPublicAssets, publicTree, publicSelection, publicAncestors,
  searchEnvironments, modelView, discTime, type PublicCatalog,
} from "../src/lib/publicAssets";

vi.mock("../src/api", () => ({
  fetchFile:vi.fn(),
  mediaUrl:(name:string) => "/api/media?path="+encodeURIComponent(name),
}));

const key="ENV026";
const checksum="12".repeat(32);
const digest=(s:string)=>createHash("sha256").update(s).digest("hex");
const names=["front","reverse","side","wide","overhead","furnace"];
const master=[
  "# 公共资产库", "", "<!-- catalogue:auto -->", "",
  "## 场地索引", "", "| 地点 | 工程 |","|---|---|",
  "| [木工铺](#env026-木工铺) | [Blender](background/ENV026/ENV026.blend) |","",
  "## ENV026 木工铺", "",
  "[打开 Blender 工程](background/ENV026/ENV026.blend)", "",
  "![内室](background/ENV026/views/ENV026_furnace_v1.png)", "",
  "![布景](background/ENV026/ENV026.svg)", "",
  "[在线勘景](http://127.0.0.1:5174/public-assets?id=ENV026)",
].join("\n");
const file=(file:string)=>({file,sha256:checksum,bytes:42});

function catalog():PublicCatalog {
  const item={
    stage:"building", id:key, name:"木工铺",category:"临街作坊",type:"木作",tags:["码头"],state:"秋日",
    anchors:["后巷"],adapt:["粮行"],refs:[{disc:"F1D1"}],sources:["note"],blender:{
      ...file(key+".blend"),preview:file(key+".glb"),checks:{connected:2},
    },plan:{...file(key+".svg"),preview:file(key+"_plan.png")},archive:file(key+".zip"),
    layout:{
      ports:[],anchors:[],
      structure:{instance:key+"-A",cutaway:["屋顶"],links:[{name:"东门"}],rooms:[
        {name:"前坪",key:"yard",kind:"outdoor",features:"矮墙",views:["front","side","wide","overhead"]},
        {name:"工房",key:"shop",kind:"indoor",features:"红砖炉",views:["reverse","furnace"]},
      ]},
      cameras:names.map(id=>({id,label:id})),
    },
    views:names.map(id=>({...file(key+"_"+id+"_v1.png"),key:id,title:id,note:id})),
  };
  return {items:[item],studies:[{id:"ENV050",stage:"study",name:"一段山坡",sources:[],refs:[],views:[
    {...file("ENV050_front_v1.png"),key:"front"},
  ]}],sources:{note:["取材","https://example.org/",""]},handbook:{
    file:"README.md",bundle:file("public-assets.zip"),bytes:new TextEncoder().encode(master).length,
    sha256:digest(master),
  }} as unknown as PublicCatalog;
}

function send(body:string) {
  vi.mocked(fetchFile).mockResolvedValueOnce({content:body} as Awaited<ReturnType<typeof fetchFile>>);
}
afterEach(()=>{cleanup();vi.clearAllMocks();vi.unstubAllGlobals();vi.restoreAllMocks();});

it("制作记录常设在公共库，刷新和目录加载期间保留原始文件地址",()=>{
  for (const data of [catalog(),null]) {
    const tree=publicTree(data);
    const records=tree.children?.find(d=>d.name==="制作记录");
    expect(records?.children?.slice(0,2).map(n=>n.name)).toEqual(["工程快照","续做记录"]);
    for(const {path} of PUBLIC_RECORDS) {
      const node=records?.children?.find(c=>c.path===path);
      expect(node?.navigation_href).toBe("/file/"+encodeURIComponent(path));
      expect(node?.lifetime).not.toBe("transient");
      expect(publicAncestors(tree,path)).toEqual([PUBLIC_DIR,PUBLIC_DIR+"/records"]);
    }
  }
});

it("公共库位于 AI Videos 内，保留地点、实例、房间、机位层级",()=>{
  const tree=publicTree(catalog());
  expect(tree.path).toBe("ai_videos/public_assets");
  const selected=publicSelection("?id=ENV026&view=furnace");
  const site=PUBLIC_DIR+"/background/ENV026";
  expect(publicAncestors(tree,selected)).toEqual([PUBLIC_DIR,PUBLIC_DIR+"/background",site,
    site+"/instance/ENV026-A",site+"/room/shop"]);
  expect(publicSelection("?id=ENV026&instance=ENV026-A")).toBe(site+"/instance/ENV026-A");
  expect(publicSelection("?id=ENV026&room=shop")).toBe(site+"/room/shop");
  expect(publicSelection("?stage=study&id=ENV050")).toBe(PUBLIC_DIR+"/background/ENV050");
  expect(publicAncestors(tree,publicSelection("?stage=study&id=ENV050&view=front"))).toContain(PUBLIC_DIR+"/study");
  expect(JSON.stringify(tree)).toContain("一段山坡");
  expect(tree.children?.[0].children?.find(a=>a.path===publicSelection("?book=1"))?.navigation_href).toBe("/public-assets?book=1");
  expect(publicAncestors(tree,site+"/view/obsolete")).toEqual([]);
});

it("图册章节、实渲、平面、研究机位与外部资料都有不重名的左栏地址",()=>{
  const data=catalog();
  data.items[0].renders=[
    {key:"front",kind:"lighting",title:"",...file(key+"_lighting_front.jpg")},
    {key:"open",kind:"plates",title:"全场",...file(key+"_plates_open.jpg")},
  ];
  const tree=publicTree(data);
  const nodes:typeof tree[]=[];
  function visit(n:typeof tree){nodes.push(n);n.children?.forEach(visit);}
  visit(tree);
  expect(new Set(nodes.map(n=>n.path)).size).toBe(nodes.length);
  const chapter=nodes.find(n=>n.path.endsWith("/env026-木工铺"));
  const entry=nodes.find(n=>n.path.endsWith("/background/ENV026"));
  expect(chapter?.name).toBe("图册 · 木工铺  ENV026");
  expect(entry?.name).toBe("木工铺");
  expect(nodes.find(n=>n.path.endsWith("/render/lighting.front"))?.name).toMatch(/^实渲 · /);
  for(const n of nodes) {
    if (!n.navigation_href?.startsWith("/public-assets"))continue;
    const url=new URL(n.navigation_href,"http://localhost/");
    expect(publicSelection(url.search,url.hash)).toBe(n.path);
    expect(publicAncestors(tree,n.path)).toContain(PUBLIC_DIR);
  }
  expect(nodes.some(n=>n.navigation_href==="https://example.org/")).toBe(true);
  const downloads=nodes.filter(n=>n.path.includes("/downloads/")).map(n=>n.path.split("/").at(-1));
  for(const filename of ["README.md", "public-assets.zip", key+"_layout.json", key+"_plan.png", key+"_lighting_front.jpg", key+"_plates_open.jpg"]) {
    expect(downloads).toContain(filename);
  }
  for (const node of nodes.filter(n=>n.navigation_href?.startsWith("#download-"))) {
    expect(node.path).toMatch(/\/downloads\/(README\.md|ENV\d{3}_layout\.json)$/);
    expect(publicAncestors(tree,node.path)).toContain(PUBLIC_DIR);
  }
  for(const url of ["?book=1#env026-木工铺","?book=1#制作与验收指南","?id=ENV026&render=lighting.front",
      "?id=ENV026&render=plates.open","?id=ENV026&render=plan","?stage=study&id=ENV050&view=front"]) {
    expect(nodes.some(n=>n.navigation_href&&decodeURIComponent(n.navigation_href)==="/public-assets"+url)).toBe(true);
  }
});

it("新图册章节、带工程的研究分类与独立地址双向对应，复用详情和机位",()=>{
  const data=catalog();
  data.handbook!.headings=["场地索引","ENV026 木工铺","制作与验收指南","西幻与仙侠 legacy","新增场记 XYZ"];
  const study=data.studies![0];
  study.category="自然";
  study.blender=data.items[0].blender;
  data.studies!.push({...study,id:"ENV051",name:"风口",category:"建筑",blender:undefined});
  const tree=publicTree(data);
  const collect=(n:typeof tree):typeof tree[]=>[n,...(n.children??[]).flatMap(collect)];
  const nodes=collect(tree);
  expect(new Set(nodes.map(n=>n.path)).size).toBe(nodes.length);
  expect(nodes.filter(n=>n.path.endsWith("/background/ENV050"))).toHaveLength(1);
  for(const suffix of ["?book=1#西幻与仙侠-legacy","?book=1#新增场记-xyz","?stage=study&model=1","?stage=study&model=1&category=自然"]) {
    const matches=nodes.filter(n=>n.navigation_href&&decodeURIComponent(n.navigation_href)==="/public-assets"+suffix);
    expect(matches).toHaveLength(1);
    const u=new URL(matches[0].navigation_href!,"http://localhost/");
    expect(publicSelection(u.search,u.hash)).toBe(matches[0].path);
    expect(publicAncestors(tree,matches[0].path)).toContain(PUBLIC_DIR);
  }
  expect(nodes.some(n=>n.path.endsWith("/model/category/建筑"))).toBe(false);
  expect(publicSelection("?stage=study&model=1&category=自然&id=ENV050")).toBe(PUBLIC_DIR+"/background/ENV050");
});

it("整场总览、揭顶和所有三维机位可从左栏进入，备选工程仍只给实际存在的模型",()=>{
  const data=catalog();
  const study=data.studies![0];
  study.category="自然";
  study.blender=data.items[0].blender;
  study.layout={...data.items[0].layout!,structure:undefined};
  data.studies!.push({...study,id:"ENV051",name:"风口",layout:undefined,blender:undefined});
  const tree=publicTree(data);
  const collect=(n:typeof tree):typeof tree[]=>[n,...(n.children??[]).flatMap(collect)];
  const nodes=collect(tree);
  for(const [id,head,codes] of [
    ["ENV026","?id=ENV026",["overview","cut",...names]],
    ["ENV050","?stage=study&id=ENV050",["overview",...names]],
  ] as const) {
    const parent=PUBLIC_DIR+"/background/"+id+"/scout/";
    for(const code of codes) {
      const addr=head+"&scout="+code;
      const hits=nodes.filter(n=>n.navigation_href==="/public-assets"+addr);
      expect(hits).toHaveLength(1);
      expect(hits[0].path).toBe(parent+code);
      expect(publicSelection(addr)).toBe(parent+code);
      expect(publicAncestors(tree,parent+code)).toContain(parent+"overview");
    }
  }
  expect(nodes.some(n=>n.path.includes("/ENV051/scout/"))).toBe(false);
  expect(nodes.some(n=>n.path.includes("/ENV050/scout/cut"))).toBe(false);
});

it("同一时刻只取一次目录，错误后可刷新，缺室内、机位重复或备选带整包时拒收", async()=>{
  for (const defect of ["indoor","camera","archive","layout","wrongId"]) {
    const data=catalog();
    const item=data.items[0];
    if(defect==="indoor")item.layout!.structure!.rooms[1].kind="outdoor";
    if(defect==="camera")item.layout!.cameras[5].id="side";
    if(defect==="archive")data.studies![0].archive=file("ENV050.zip");
    if(defect==="layout")item.layout!.structure!.rooms[1].views=["front","furnace"];
    if(defect==="wrongId")item.views[0].file="ENV051_front_v1.png";
    send(JSON.stringify(data));
    await expect(loadPublicAssets()).rejects.toThrow("请核对公共资产目录");
  }
  send(JSON.stringify(catalog()));
  const [first,second]=await Promise.all([loadPublicAssets(),loadPublicAssets()]);
  expect(first).toBe(second);
  expect(fetchFile).toHaveBeenCalledTimes(6);
  expect(fetchFile).toHaveBeenLastCalledWith(PUBLIC_INDEX);
});

it("缩略图只用于选景，下载、正文及左栏只认本机位登记的原图",async()=>{
  const data=catalog();
  const view=data.items[0].views[0];
  view.thumbnail=file("ENV026_reverse_v1_thumb.jpg");
  send(JSON.stringify(data));
  await expect(loadPublicAssets()).rejects.toThrow("请核对公共资产目录");
  view.thumbnail=file("ENV026_front_v1_thumb.jpg");
  send(JSON.stringify(data));
  const current=await loadPublicAssets();
  expect(current.items[0].views[0].thumbnail?.file).toBe("ENV026_front_v1_thumb.jpg");
  expect(JSON.stringify(publicTree(current))).not.toContain("_thumb.jpg");
  expect(JSON.stringify(publicTree(current))).toContain("ENV026_front_v1.png");
  expect(bookMedia(current).get("background/ENV026/views/ENV026_front_v1.png")?.file).toBe("ENV026_front_v1.png");
});

it("可同时搜索房间、拍摄用途和来源分片并按类别筛选",()=>{
  const {items}=catalog();
  expect(searchEnvironments(items,"工房  红砖炉 F1D1","临街作坊",true)).toHaveLength(1);
  expect(searchEnvironments(items,"粮行 env026","",false)).toHaveLength(1);
  expect(searchEnvironments(items,"粮行","室内",false)).toHaveLength(0);
  expect(searchEnvironments(items,"粮行 雨天","",false)).toHaveLength(0);
});

it("保留分片毫秒与 Blender 米制机位，正南的摄影机位于 GLB 的正 Z 轴",()=>{
  expect(discTime(3723067)).toBe("01:02:03.067");
  const c=modelView({id:"front",label:"向北",eye:[3,-3,2],target:[3,4,2],lens:35});
  expect(c.target).toBe("3m 2m -4m");
  expect(c.orbit).toBe("0rad "+(Math.PI/2)+"rad 7m");
  expect(parseFloat(c.field)).toBeCloseTo(32.27,1);
  const overhead=modelView({id:"overhead",label:"正俯拍",eye:[0,7,52],target:[0,7,6],lens:14});
  expect(overhead.orbit).toBe("0rad 0rad 46m");
});

it("同一份 MD 展示本实例的照片、校核图和工程，仅允许登记过的文件",async()=>{
  const data=catalog();
  data.items[0].views[0].thumbnail=file("ENV026_front_v1_thumb.jpg");
  const files=bookMedia(data);
  expect(files.size).toBe(9);
  const proof={kind:"lighting" as const,key:"front",file:"ENV026_lighting_front.jpg",sha256:"d".repeat(64),title:""};
  const plate={...proof,kind:"plates" as const,key:"open",file:"ENV026_plates_open.jpg",title:"揭顶"};
  data.items[0].renders=[proof,plate,{...proof,file:"ENV050_lighting_front.jpg"},{...proof,key:"../",file:"ENV026_lighting_../.jpg"}];
  const media=bookMedia(data);
  expect(media.size).toBe(11);
  expect(media.get("background/ENV026/renders/ENV026_lighting_front.jpg")).toBe(proof);
  expect(media.get("background/ENV026/renders/ENV026_plates_open.jpg")).toBe(plate);
  expect(files.has("background/ENV050/views/ENV050_front_v1.png")).toBe(false);
  expect(files.has("../foo.blend")).toBe(false);
  send(master);
  Object.defineProperty(Element.prototype,"scrollIntoView",{configurable:true,value:vi.fn()});
  try {
    render(<MemoryRouter><PublicAssetBook data={data} guide={data.handbook!}/></MemoryRouter>);
    expect(await screen.findByRole("link",{name:"打开 Blender 工程"},{timeout:8000})).toHaveAttribute("download","ENV026.blend");
    const link=screen.getByRole("link",{name:"木工铺"});
    expect(link.querySelector(".pa-location-cover")?.getAttribute("src")).toContain("ENV026_front_v1_thumb.jpg");
    expect(screen.queryByText(/catalogue:auto/)).toBeNull();
    expect(screen.getByRole("link",{name:"在线勘景"})).toHaveAttribute("href","/public-assets?id=ENV026");
    expect(screen.getByAltText("内室").getAttribute("src")).toContain("ENV026_furnace_v1.png");
    expect(screen.getByAltText("布景").getAttribute("src")).toContain("ENV026_plan.png");
    expect(document.getElementById(chapterAnchor(key,"木工铺"))).toHaveTextContent("ENV026 木工铺");
  } finally {
    cleanup();
    Reflect.deleteProperty(Element.prototype,"scrollIntoView");
  }
},12000);

it("目录与图册版本错开时阻止混用并保留重试操作",async()=>{
  const data=catalog();
  send(master+"old");
  render(<MemoryRouter><PublicAssetBook data={data} guide={data.handbook!}/></MemoryRouter>);
  await waitFor(()=>expect(screen.getByRole("alert")).toHaveTextContent("图册长度已变"));
  expect(screen.queryByAltText("内室")).toBeNull();
  expect(screen.getByRole("button",{name:"重新读取"})).toBeEnabled();
});

it("原始坐标、矢量图及校验表都有独立下载入口，保留文件字节",async()=>{
  const data=catalog(), item=data.items[0];
  const raw='{\r\n  "units": "米",\r\n  "n": 4.00\r\n}\r\n';
  item.coordinates={file:key+"_layout.json",bytes:new TextEncoder().encode(raw).length,sha256:digest(raw)};
  item.plan!.vector=file(key+"_drawing.txt");
  item.archive!.manifest=file(key+"_SHA256SUMS.txt");
  data.handbook!.bundle.manifest=file("public-assets_SHA256SUMS.txt");
  const tree=publicTree(data);
  const paths:string[]=[];
  function record(n:typeof tree) {
    if(n.navigation_href==="#download-document")paths.push(n.path);
    n.children?.forEach(record);
  }
  record(tree);
  const base=PUBLIC_DIR+"/background/"+key+"/downloads/";
  expect(paths.sort()).toEqual([base+key+".svg",base+key+"_SHA256SUMS.txt",base+key+"_layout.json",
    PUBLIC_DIR+"/README.md/downloads/public-assets_SHA256SUMS.txt"].sort());
  send(raw);
  expect(await readPublication(item.coordinates)).toBe(raw);
  send(raw.trimEnd());
  await expect(readPublication(item.coordinates)).rejects.toThrow("长度已变");
  await expect(readPublication(file("../other.md"))).rejects.toThrow("未知");
  item.plan!.vector.file="ENV001_drawing.txt";
  send(JSON.stringify(data));
  await expect(loadPublicAssets()).rejects.toThrow("请核对公共资产目录");
});

it("首层按资产类型分区，制作指南只登记一次，环境资产直接列场地，备选和来源保留在制作记录",()=>{
  for(const data of [null,catalog()]){
    const tree=publicTree(data);
    expect(tree.children?.map(n=>n.name)).toEqual(["制作指南与模板","环境资产","人物资产","道具资产","其他资产","制作记录"]);
    for(const node of tree.children!.slice(0,5)) {
      const url=new URL(node.navigation_href!,"http://localhost");
      expect(publicSelection(url.search)).toBe(node.path);
    }
    if(data) {
      expect(publicAncestors(tree,publicSelection("?book=1","#制作与验收指南"))).toEqual([PUBLIC_DIR,PUBLIC_DIR+"/guides"]);
      expect(publicAncestors(tree,publicSelection("?stage=study"))).toContain(PUBLIC_DIR+"/records");
      expect(tree.children?.[1].children?.map(s=>s.name)).toEqual(data.items.map(s=>s.name));
      expect(publicSelection("?category=临街作坊")).toBe(PUBLIC_DIR+"/background");
    }
  }
});

function nestedCatalog() {
  const data=catalog(),item=data.items[0],spec=item.layout!.structure!;
  const inst=spec.instance;
  item.assembly=file(inst+".blend");
  item.coordinates=file(key+"_layout.json");
  item.spaceIndex=file(key+"_spaces.json");
  item.blender!.objects=6;
  item.stateImages=["refit","fire"].map(state=>({...file(key+"_state_"+state+"_furnace.jpg"),state,camera:"furnace"}));
  const nodes:SpaceGraph["nodes"]={};
  const rows:[[string,string|null,string],...[string,string,string][]]=[
    [key,null,"木工铺"],[inst,key,"秋日"],["yard",inst,"前坪"],["house","yard","东屋"],
    ["floor","house","一层"],["shop","floor","工房"],
  ];
  rows.forEach(([k,parent,title],i)=>{
    const states:SpaceNode["states"]={normal:{title:"正常",inherits:null}};
    if(i>=2)states.refit={title:"改造后",inherits:"normal",from:"yard"};
    if(i>=3)states.fire={title:"改造后起火",inherits:"refit",from:"house"};
    nodes[k]={title,parent,kind:i===5?"房间":"建筑",area:i===2||i===5?k:null,site:key,states,
      cameras:spec.rooms.find(r=>r.key===k)?.views??[],
      placement:{origin:[0,0,0],size:[7-i,7-i,7-i],yaw:0},collections:[k],ownObjects:1,objects:6-i};
  });
  const graph:SpaceGraph={schemaVersion:"environment-spaces/v1",nodes,site:key,instance:inst,base:checksum,
    assembly:checksum,layout:checksum,axes:"Z-up",units:"m",passages:spec.links,variants:{
      refit:{at:"yard",title:"改造后",description:"添置橱柜",changes:{shop:"添置橱柜"},inherits:"normal",proofs:["furnace"]},
      fire:{at:"house",title:"改造后起火",description:"静态火光",changes:{shop:"炉火"},inherits:"refit",proofs:["furnace"]},
    },scenes:{
      normal:{scene:"正常",added:0,local:0,inherited:[],geometry:0},
      refit:{scene:"改造后",added:2,local:2,inherited:[],geometry:2},
      fire:{scene:"改造后起火",added:1,local:3,inherited:["refit"],geometry:1},
    }};
  item.spaces=verifySpaces(item,graph);
  return {data,item,graph};
}

it("旧网页仍占用 GLB 时，仅允许与校验值相符的新版模型，离线文件名保持不变",async()=>{
  const data=catalog();
  const preview=data.items[0].blender!.preview;
  preview.file=key+"_"+preview.sha256.slice(0,16)+".glb";
  send(JSON.stringify(data));
  expect(bookMedia(await loadPublicAssets()).get("background/"+key+"/"+key+".glb")?.file).toBe(preview.file);
  preview.file=key+"_abcdabcdabcdabcd.glb";
  send(JSON.stringify(data));
  await expect(loadPublicAssets()).rejects.toThrow();
});

it("从场地名、房间和状态搜索到已经登记的左栏节点",()=>{
  const {item,graph,data}=nestedCatalog();
  expect(matchingSpaces([item],"")).toEqual([]);
  expect(matchingSpaces([item],"起火").map(m=>m.href)).toEqual(["/public-assets?id=ENV026&instance=ENV026-A&space=house&state=fire"]);
  expect(matchingSpaces([item],"东屋 工房 改造后").map(m=>m.href)).toEqual(["/public-assets?id=ENV026&instance=ENV026-A&space=shop&state=refit"]);
  const match=matchingSpaces([item],"木工铺 工房 起火");
  expect(match).toHaveLength(1);
  expect(match[0].label).toBe("木工铺 › 前坪 › 东屋 › 一层 › 工房 · 改造后起火");
  const active=publicSelection(new URL(match[0].href,"http://localhost").search);
  expect(publicAncestors(publicTree(data),active)).toContain(PUBLIC_DIR+"/background/"+graph.site+"/room/shop");
  expect(matchingSpaces([item],"前坪 起火")[0].href).toContain("space=house&state=fire");
});

it("集合定位沿用米制坐标，揭顶保留集合中心，远景范围不截断",()=>{
  const placement:SpaceNode["placement"]={origin:[5,-3,17],size:[3,4,0.5],yaw:0};
  const regular=spacePose(placement,false);
  const top=spacePose(placement,true);
  expect(regular.target).toBe("5m 17m 3m");
  expect(top.target).toBe(regular.target);
  expect(regular.orbit).not.toEqual(top.orbit);
  expect(parseFloat(top.orbit.split(" ")[2])).toBeCloseTo(1.9*Math.hypot(3,4,.5));
  const large=spacePose({...placement,size:[2180,2210,290]},false);
  expect(parseFloat(large.maxOrbit.split(" ")[2])).toBeGreaterThan(parseFloat(large.orbit.split(" ")[2]));
});

it("城、实例、院、屋、层、房间逐层展开，状态继承不复制工程和机位",()=>{
  const {data,graph,item}=nestedCatalog();
  const tree=publicTree(data);
  const collect=(n:typeof tree):typeof tree[]=>[n,...(n.children??[]).flatMap(collect)];
  const nodes=collect(tree);
  const base=PUBLIC_DIR+"/background/ENV026";
  const house=base+"/room/house", shop=base+"/room/shop";
  const selected=publicSelection("?id=ENV026&instance=ENV026-A&space=shop&state=fire");
  expect(publicAncestors(tree,selected)).toEqual([PUBLIC_DIR,PUBLIC_DIR+"/background",base,
    base+"/instance/ENV026-A",base+"/room/yard",house,base+"/room/floor",shop,shop+"/states"]);
  expect(stateChain(graph,"fire")).toEqual(["normal","refit","fire"]);
  expect(shotUrl(item,"furnace")).toBe("/public-assets?id=ENV026&instance=ENV026-A&space=shop&view=furnace");
  expect(nodes.filter(n=>n.path===base+"/view/furnace")).toHaveLength(1);
  expect(nodes.filter(n=>n.path.endsWith(".blend"))).toHaveLength(1);
  expect(nodes.filter(n=>n.path.endsWith("_state_fire_furnace.jpg"))).toHaveLength(1);
  expect(publicSelection("?id=ENV026&room=shop")).toBe(shop);
  expect(searchEnvironments([item],"东屋 起火","",false)).toEqual([item]);
  const address=nodes.filter(n=>n.navigation_href?.startsWith("/public-assets"));
  expect(new Set(address.map(n=>n.navigation_href)).size).toBe(address.length);
  for(const n of address) {
    const u=new URL(n.navigation_href!,"http://localhost");
    expect(publicSelection(u.search,u.hash)).toBe(n.path);
  }
});

it("拒绝循环层级、重复机位、越域状态、损坏的父状态和跨版本工程",()=>{
  const {item,graph}=nestedCatalog();
  const changes:((s:SpaceGraph)=>void)[]=[
    s=>{s.nodes.house.parent="shop";},
    s=>{s.nodes.house.cameras=["front"];},
    s=>{s.variants.fire.changes={yard:"越界"};},
    s=>{s.variants.refit.inherits="fire";},
    s=>{s.assembly="aa".repeat(32);},
    s=>{s.nodes.floor.objects=5;},
    s=>{s.nodes.shop.collections=["house"];},
    s=>{delete s.nodes.shop.states.refit;},
  ];
  for(const mutate of changes) {
    const s=structuredClone(graph);
    mutate(s);
    expect(()=>verifySpaces(item,s)).toThrow();
  }
});

it("分卷空间表按原始字节读取，禁止从未登记目录载入",async()=>{
  const {data,item,graph}=nestedCatalog();
  const body=JSON.stringify(graph);
  const index=JSON.stringify({...data,items:[{...item,spaces:undefined,spaceIndex:{
    file:key+"_spaces.json",bytes:new TextEncoder().encode(body).length,sha256:digest(body)}}]});
  send(index);send(body);
  expect((await loadPublicAssets()).items[0].spaces?.nodes.shop.parent).toBe("floor");
  send(index.replace("ENV026_spaces.json","../outside.json"));
  await expect(loadPublicAssets()).rejects.toThrow();
  send(index);send(body+" ");
  await expect(loadPublicAssets()).rejects.toThrow();
});
