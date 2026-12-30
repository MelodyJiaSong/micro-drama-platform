import { childrenOf, spaceUrl, verifySpaces, shotUrl, type SpaceGraph } from "./publicSpaces";
import { fetchFile, mediaUrl } from "../api";
import type { TreeNode } from "../types";

export const PUBLIC_ASSETS_PATH = "/public-assets";
// A virtual folder inside the AI Videos tree, independent of drama and series folders.
export const PUBLIC_DIR = "ai_videos/public_assets";
export const SHARED_ROOT = "ai_videos/_shared";
export const PUBLIC_INDEX = SHARED_ROOT + "/_internal/public_assets/catalog.json";
export const PUBLIC_RECORDS = [
  {name:"工程快照",file:"progress.md"},
  {name:"续做记录",file:"CHECKPOINT.md"},
].map(({name,file})=>({name,path:PUBLIC_INDEX.slice(0,PUBLIC_INDEX.lastIndexOf("/")+1)+file}));
export const publicFileUrl = (file: string, sha256: string): string =>
  mediaUrl(PUBLIC_INDEX.slice(0, PUBLIC_INDEX.lastIndexOf("/") + 1) + file, parseInt(sha256.slice(0, 12), 16));

export type Point = [number, number, number];
export type Room = {
  key: string; name: string; kind: "outdoor"|"indoor"|"transition";
  bounds: [number,number,number,number,number,number]; views: string[]; features: string;
};
export type Building = {
  instance: string; building: string; rooms: Room[];
  links: {name:string; fromRoom:string; toRoom:string; xyz: Point; width:number; height:number}[];
  stations: {name:string; xyz: Point; radius:number}[];
  branches: {name:string; path:Point[]}[];
  cutaway:string[]; notes:string[];
};
export type Survey = {
  structure?: Building;
  districts?: {name:string; rooms:string[]}[];
  footprints?: {points:Point[]; fill:string; width?:number}[];
  origin: string;
  bounds: [number, number, number, number];
  path: Point[];
  zones: {name: string; area: [number, number, number, number]; fill: "land" | "water" | "floor" | "wall" | "road" | "quarry" | "void" | "ridge" | "stone" | "stonework" | "deck" | "tree" | "roof" | "court" | "ramp"}[];
  cameras: {id: string; eye: Point; target: Point; lens: number; label: string; hideLayers?:number[]}[];
  anchors: {name: string; xyz: Point}[];
  ports: {name: string; xyz: Point; note: string}[];
};
export type Model = {
  file: string; sha256: string; objects: number;
  materials?: number;
  checks?: {
    connected: number; openings: {name:string; rays:number}[];
    turns: {name:string; diameter_m:number}[]; branches:{name:string; length_m:number; n:number}[];
  };
  preview: {file: string; sha256: string; bytes: number};
  access: {length_m: number; n: number; test_width_m: number; test_height_m: number; highest_step_m: number};
  visibility: {label: string; visible: boolean}[];
  cameras: {id: string; aim_clear: boolean; first_hit: string | null}[];
};
export type View = {
  key: string; title: string; file: string; width: number; height: number;
  sha256: string; request: string; note: string; thumbnail?:Publication;
};
export type Publication = {file:string; sha256:string; bytes:number};
type Package = Publication & {manifest?:Publication};
export type Environment = {
  id: string; name: string; category: string; type: string; version: string; tags: string[];
  state: string; look: string; scale: string; summary: string; observation: string; intent: string;
  anchors: string[]; route: string; light: string; adapt: string[]; avoid: string;
  views: View[]; prompt: string; sources: string[]; limits: string;
  refs: {disc: string; ms: number; note: string}[];
  layout?: Survey; blender?: Model; stage: "building"|"study";
  archive?: Package; coordinates?:Publication;
  spaceIndex?:Publication; assembly?:Publication; spaces?:SpaceGraph;
  stateImages?:(Publication & {state:string; camera:string})[];
  renders?: {key:string;kind:"lighting"|"plates";title:string;file:string;sha256:string}[];
  plan?: {file:string; sha256:string; vector?:Publication; preview?:{file:string;sha256:string};svg?:string};
  reviewLabel?: string; evidence?: string;
};
export type PublicCatalog = {
  handbook?: {headings?:string[]; file:string; sha256:string; bytes:number; bundle:Package};
  title: string; origin: string; version: string; series: string; purpose: string;
  sources: Record<string,[string,string,string]>; items: Environment[]; studies?: Environment[];
};

function completeCoverage(a: Environment) {
  const spec=a.layout?.structure;
  const rooms=spec?.rooms;
  if (!a.layout || !rooms || !spec?.links.length || !spec.cutaway?.length ||
      a.blender?.checks?.connected!==rooms.length || !a.views || a.views.length<5 ||
      a.layout.cameras?.length!==a.views.length) return false;
  const angles=rooms.flatMap(r=>r.views);
  const cameras=a.layout.cameras.map(c=>c.id);
  return ["indoor","outdoor"].every(kind=>rooms.filter(r=>r.kind===kind).flatMap(r=>r.views).length>=2) &&
    ["front","reverse","side","wide","overhead"].every(v=>angles.includes(v)) &&
    new Set(angles).size===a.views.length && angles.length===a.views.length &&
    new Set(a.views.map(v=>v.key)).size===a.views.length &&
    a.views.every(v=>angles.includes(v.key) && cameras.includes(v.key));
}

function owned(file:Publication|undefined,name:string) {
  return file===undefined || (!!file && file.file===name && file.bytes>0 && /^[a-f0-9]{64}$/.test(file.sha256));
}

async function readPublicAssets(): Promise<PublicCatalog> {
  const file = await fetchFile(PUBLIC_INDEX);
  const catalog = JSON.parse(file.content) as PublicCatalog;
  const studies = catalog.studies ?? [];
  const guide=catalog.handbook;
  const headings=guide?.headings;
  if ((headings!==undefined && (!Array.isArray(headings) ||
      headings.some(t=>typeof t!=="string" || !t.trim() || /[\\/#?]/.test(t)) ||
      new Set(headings.map(headingAnchor)).size!==headings.length)) ||
      (guide && (guide.file!=="README.md" || guide.bundle?.file!=="public-assets.zip" || !guide.sha256 ||
      !owned(guide.bundle.manifest,"public-assets_SHA256SUMS.txt") || !guide.bundle.sha256 || !guide.bytes || !guide.bundle.bytes)) || !Array.isArray(catalog.items) || !Array.isArray(studies) || !catalog.sources ||
      catalog.items.some(a => a.stage!=="building" || !a.blender?.checks || !a.layout?.structure?.rooms?.length ||
        a.archive?.file!==a.id+".zip" || (guide && (a.plan?.file!==a.id+".svg" || (a.plan.preview ? a.plan.preview.file!==a.id+"_plan.png" : !a.plan.svg))) ||
        !completeCoverage(a)) ||
      studies.some(a => a.stage!=="study" || a.archive) ||
      new Set([...catalog.items,...studies].map(a=>a.id)).size!==catalog.items.length+studies.length ||
      [...catalog.items,...studies].some(a => !/^ENV\d{3,}$/.test(a.id) || !a.name || !a.views?.length || !Array.isArray(a.refs)
        || !a.views.every(v => /^ENV\d+_[a-z]+_v\d+\.png$/.test(v.file) && v.file.startsWith(a.id + "_") &&
          owned(v.thumbnail,v.file.slice(0,-4)+"_thumb.jpg"))
        || (a.layout && (!a.layout.cameras?.length || !a.layout.ports || !a.layout.anchors ||
          a.layout.cameras.some(c=>!/^\w+$/.test(c.id)||["overview","cut"].includes(c.id)||
            (c.hideLayers!==undefined && (!Array.isArray(c.hideLayers) || c.hideLayers.some(i=>!Number.isInteger(i)||i<0||i>=(a.layout?.structure?.cutaway.length??0))))) ||
          new Set(a.layout.cameras.map(c=>c.id)).size!==a.layout.cameras.length))
        || (a.blender && (!a.layout || a.blender.file !== a.id+".blend" ||
          !a.blender.preview || !/^[a-f0-9]{64}$/.test(a.blender.preview.sha256) ||
          ![a.id+".glb",a.id+"_"+a.blender.preview.sha256.slice(0,16)+".glb"].includes(a.blender.preview.file)))
        || !owned(a.coordinates,a.id+"_layout.json") || !owned(a.archive?.manifest,a.id+"_SHA256SUMS.txt")
        || !owned(a.plan?.vector,a.id+"_drawing.txt") || (a.plan?.vector && a.plan.vector.sha256!==a.plan.sha256)
        || !a.sources?.every(id => catalog.sources[id]?.[1]?.startsWith("https://")))) {
    throw new Error("请核对公共资产目录及其图片、来源登记。");
  }
  // Keep the sidebar catalog small. Each registration is pinned to its own instance.
  // Validate the location before reading a second file, even for a hand-edited catalog.
  await Promise.all(catalog.items.map(async item=>{
    if(!item.spaceIndex && !item.assembly && !item.stateImages)return;
    if(!item.spaceIndex || !owned(item.spaceIndex,item.id+"_spaces.json") || !item.assembly ||
       !owned(item.assembly,item.layout?.structure?.instance+".blend"))throw new Error(item.id+" 的工程登记不完整。");
    item.spaces=verifySpaces(item,JSON.parse(await readPublication(item.spaceIndex)) as SpaceGraph);
  }));
  return catalog;
}

let pending: Promise<PublicCatalog> | undefined;
export function loadPublicAssets() {
  return pending ??= readPublicAssets().finally(() => { pending = undefined; });
}

export const BOOK_NODE=PUBLIC_DIR+"/README.md";
export const STUDY_NODE=PUBLIC_DIR+"/study";
export const PUBLIC_SECTIONS=[
  {id:"guides", name:"制作指南与模板"},
  {id:"background", name:"环境资产"},
  {id:"characters", name:"人物资产"},
  {id:"props", name:"道具资产"},
  {id:"other", name:"其他资产"},
] as const;
export type PublicSection=typeof PUBLIC_SECTIONS[number]["id"];
export function sectionHref(id:PublicSection) {return PUBLIC_ASSETS_PATH+"?section="+id;}
export function guideSections(catalog:PublicCatalog) {
  return bookSections(catalog).filter(title=>/指南|模板|空间、实例与状态|登记与交接/.test(title));
}
export function headingAnchor(title:string) {
  return title.toLowerCase().replaceAll(" ","-");
}

export function chapterAnchor(id:string,name:string) {
  return headingAnchor(id+" "+name);
}

/** Handbooks predating the section list have just the two fixed sections and the sites. */
export function bookSections(catalog:PublicCatalog) {
  if(!catalog.handbook)return [];
  const sites=new Set(catalog.items.map(a=>chapterAnchor(a.id,a.name)));
  return (catalog.handbook.headings??["场地索引","制作与验收指南"]).filter(h=>!sites.has(headingAnchor(h)));
}

export function proofId(r:NonNullable<Environment["renders"]>[number]) {
  return r.kind+"."+r.key;
}

export const proofHref=(id:string,proof:string)=>PUBLIC_ASSETS_PATH+"?id="+id+"&render="+proof;

export function validRender(a:Environment,r:NonNullable<Environment["renders"]>[number]):boolean {
  return /^[a-z0-9_]+$/.test(r.key) && (r.kind==="lighting" || r.kind==="plates") &&
    r.file===a.id+"_"+r.kind+"_"+r.key+".jpg";
}

function folder(name:string,path:string,children:TreeNode[],href?:string):TreeNode {
  return {type:"directory",name,path,children,navigation_href:href};
}

function link(name:string,path:string,href:string):TreeNode {
  return {type:"file",name,path,navigation_href:href};
}

function download(path:string,name:string,file:{file:string;sha256:string}):TreeNode {
  return link(name,path+"/downloads/"+file.file,publicFileUrl(file.file,file.sha256));
}

/** Match the ZIP bytes exactly, including CRLF, decimal formatting and final newline. */
export async function readPublication(source:Publication) {
  if(!/^(?:README\.md|ENV\d{3,}_(?:drawing\.txt|layout\.json|spaces\.json)|(?:ENV\d{3,}|public-assets)_SHA256SUMS\.txt)$/.test(source.file)) {
    throw new Error("未知的公共资产文件。");
  }
  const path=PUBLIC_INDEX.slice(0,PUBLIC_INDEX.lastIndexOf("/")+1)+source.file;
  const {content}=await fetchFile(path);
  const bytes=new TextEncoder().encode(content);
  if (bytes.length!==source.bytes) throw new Error("图册长度已变，请刷新目录。");
  if (window.crypto?.subtle) {
    const digest=await window.crypto.subtle.digest("SHA-256",bytes);
    const hex=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");
    if(hex!==source.sha256) throw new Error("图册和当前目录的版本不同，请刷新目录。");
  }
  return content;
}

export function publishedName(doc:Publication) {
  return doc.file.replace(/_drawing\.txt$/,".svg");
}

export async function downloadPublication(doc:Publication) {
  const text=await readPublication(doc);
  const link=document.createElement("a");
  // The vector drawing is a download. No SVG or other file content is injected into this page.
  link.href=URL.createObjectURL(new Blob([text],{type:"application/octet-stream"}));
  link.download=publishedName(doc);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}

function published(path:string,label:string,doc:Publication) {
  return link(label,path+"/downloads/"+publishedName(doc),"#download-document");
}

export function downloadLayout(layout:Survey, model?:Model) {
    const href=URL.createObjectURL(new Blob([JSON.stringify(layout,null,2)],{type:"application/json"}));
    const a=document.createElement("a");
    a.href=href;
    a.download=(model?.file.replace(/\.blend$/,"") || "survey")+"_layout.json";
    a.click();
    setTimeout(()=>URL.revokeObjectURL(href),1000);
}

/** Use native browser behavior for catalog downloads and the verified source list only. */
export function followPublicAttachment(node:TreeNode):boolean {
  if (!node.path.startsWith(PUBLIC_DIR+"/") || !node.navigation_href) return false;
  const href=node.navigation_href;
  if (node.path===BOOK_NODE+"/downloads/README.md" && href==="#download-book") {
    Promise.all([loadPublicAssets(),import("../components/PublicAssetBook")])
      .then(([data,book])=>book.downloadHandbook(data))
      .catch(()=>window.location.assign(PUBLIC_ASSETS_PATH+"?book=1"));
    return true;
  }
  if(href==="#download-document") {
    void loadPublicAssets().then(data=>{
      const candidates:[string,Publication|undefined][]=[[BOOK_NODE,data.handbook?.bundle.manifest]];
      for(const a of [...data.items,...data.studies??[]]) {
        const base=PUBLIC_DIR+"/background/"+a.id;
        candidates.push([base,a.coordinates],[base,a.spaceIndex],[base,a.archive?.manifest],[base,a.plan?.vector]);
      }
      const doc=candidates.find(([path,f])=>f && path+"/downloads/"+publishedName(f)===node.path)?.[1];
      if (!doc)throw new Error("目录已更新，找不到对应文件。");
      return downloadPublication(doc);
    }).catch(()=>window.alert("无法下载与当前图册一致的文件，请刷新后重试。"));
    return true;
  }
  if(href==="#download-layout") {
    const id=node.path.match(/\/background\/(ENV\d{3})\/downloads\/\1_layout\.json$/)?.[1];
    if(!id)return true;
    void loadPublicAssets().then(data=>{
      const item=[...data.items,...data.studies??[]].find(a=>a.id===id);
      if(!item?.layout || !item.blender)throw new Error("该场地没有可下载的坐标文件。");
      downloadLayout(item.layout,item.blender);
    }).catch(()=>window.location.assign(PUBLIC_ASSETS_PATH));
    return true;
  }
  const a=document.createElement("a");
  if (node.path.startsWith(PUBLIC_DIR+"/sources/") && href.startsWith("https://")) {
    a.target="_blank";
    a.rel="noopener noreferrer";
  } else if (node.path.includes("/downloads/") && href.startsWith("/api/media?")) {
    const name=node.path.split("/").at(-1)??"";
    if(!/^(?:public-assets\.zip|ENV\d+[a-z0-9_]*\.(?:png|blend|glb|zip|jpg))$/.test(name)) return true;
    const content=new URLSearchParams(href.slice(href.indexOf("?")+1)).get("path");
    if(content!==PUBLIC_INDEX.slice(0,PUBLIC_INDEX.lastIndexOf("/")+1)+name)return true;
    a.download=name;
  } else return false;
  a.href=href;
  document.body.appendChild(a);
  a.click();
  a.remove();
  return true;
}

function statesAt(a:Environment,data:SpaceGraph,key:string,path:string,site:string):TreeNode[] {
  const states=Object.entries(data.nodes[key].states);
  if(states.length<2)return [];
  return [folder("状态",path+"/states",states.map(([id,row])=>{
    const heading=row.title+(row.from && row.from!==key?" · 继承":"");
    const url=spaceUrl(data,key,id);
    const images=Object.entries(data.variants).find(([state,variant])=>id===state && variant.at===key)
      ? a.stateImages?.filter(f=>f.state===id)??[] : [];
    const node=path+"/state/"+id;
    return images.length?folder(heading,node,images.map(f=>download(site,
      (a.views.find(v=>v.key===f.camera)?.title??f.camera)+" · "+row.title+" ↓",f)),url)
      :link(heading,node,url);
  }))];
}

function spaceTree(a:Environment,data:SpaceGraph,parent:string,site:string):TreeNode[] {
  return childrenOf(data,parent).map(id=>{
    const n=data.nodes[id];
    const path=site+"/room/"+id;
    const children=[...statesAt(a,data,id,path,site),...spaceTree(a,data,id,site)];
    for(const k of n.cameras) {
      const v=a.views.find(pic=>pic.key===k)!;
      children.push(link(v.title??k,site+"/view/"+k,shotUrl(a,k)));
    }
    const url=spaceUrl(data,id);
    return children.length?folder(n.title,path,children,url):link(n.title,path,url);
  });
}

function siteTree(a:Environment):TreeNode {
  const path=PUBLIC_DIR+"/background/"+a.id;
  const href=PUBLIC_ASSETS_PATH+"?"+(a.stage==="study"?"stage=study&":"")+"id="+a.id;
  const spec=a.layout?.structure;
  const title=a.name;
  if(!spec&&!a.views?.length)return link(title,path,href);
  const camera=(v:string)=>link(a.views.find(pic=>pic.key===v)?.title??v,path+"/view/"+v,href+"&view="+v);
  const views=spec?spec.rooms.map(r=>folder(r.name,path+"/room/"+r.key,
    r.views.map(camera),href+"&room="+r.key)):a.views.map(v=>camera(v.key));
  const spaces=a.spaces;
  const instancePath=path+"/instance/"+spec?.instance;
  const topics=spaces?[...statesAt(a,spaces,spaces.instance,instancePath,path),...spaceTree(a,spaces,spaces.instance,path)]:views;
  const documents:TreeNode[]=[];
  if(a.archive) documents.push(download(path,spaces?"分层总装与全套资产 ZIP ↓":"整套资产 ZIP ↓",a.archive));
  if(a.blender) documents.push(download(path,spaces?"Blender 基础模型 ↓":"Blender 工程 ↓",a.blender),download(path,"轻量 GLB ↓",a.blender.preview));
  if(a.archive?.manifest) documents.push(published(path,"文件校验表 ↓",a.archive.manifest));
  if(a.spaceIndex) documents.push(published(path,"空间与状态登记 ↓",a.spaceIndex));
  if(a.coordinates) documents.push(published(path,"米制坐标与路径 ↓",a.coordinates));
  else if(a.layout && a.blender) documents.push(link("米制坐标与路径 ↓",path+"/downloads/"+a.id+"_layout.json","#download-layout"));
  if(a.plan?.preview) documents.push(link("平面与通路",path+"/render/plan",proofHref(a.id,"plan")));
  if(a.plan?.vector) documents.push(published(path,"矢量平面图 SVG ↓",a.plan.vector));
  const checks:TreeNode[]=[];
  const images:TreeNode[]=[];
  if(a.plan?.preview) images.push(download(path,"平面与通路 ↓",a.plan.preview));
  for (const r of a.renders??[]) {
    if(!validRender(a,r))continue;
    const code=proofId(r);
    const name=r.kind==="plates"?(r.key==="west"?"高位 · ":"揭顶 · ")+r.title:
      "实渲 · "+(a.views.find(v=>v.key===r.key)?.title??r.key);
    (r.kind==="plates"?documents:checks).push(link(name,path+"/render/"+code,proofHref(a.id,code)));
    images.push(download(path,name+" ↓",r));
  }
  if(a.blender && a.layout) {
    const scout=(code:string,label:string)=>link(label,path+"/scout/"+code,shotUrl(a,code,"scout"));
    const cameras=a.layout.cameras.map(c=>scout(c.id,"三维 · "+(c.label??c.id)));
    if(spec?.cutaway.length)cameras.unshift(scout("cut","三维 · 揭开屋顶"));
    topics.push(folder("三维勘景 · 总览",path+"/scout/overview",cameras,shotUrl(a,"overview","scout")));
  }
  if(documents.length) topics.push(folder("工程与图纸",path+"/documents",documents));
  if(checks.length) topics.push(folder("原图与模型实渲",path+"/renders",checks));
  topics.push(folder("下载原图",path+"/originals",a.views.map(v=>download(path,(v.title??v.key)+" ↓",v))));
  if(images.length) topics.push(folder("下载图纸和实渲",path+"/proofs",images));
  if(!spec)return folder(title,path,topics,href);
  const instance=folder("实例 · "+a.state,instancePath,topics,href+"&instance="+spec.instance);
  return folder(title,path,[instance,...(spaces?statesAt(a,spaces,spaces.site,path,path):[])],href);
}

export function publicTree(catalog:PublicCatalog|null):TreeNode {
  const items=catalog?.items??[];
  const guides:TreeNode[]=[], background:TreeNode[]=[];
  const children=PUBLIC_SECTIONS.map(({id,name})=>folder(name,PUBLIC_DIR+"/"+id,
    id==="guides"?guides:id==="background"?background:[],sectionHref(id)));
  if(catalog?.handbook) {
    const uri=PUBLIC_ASSETS_PATH+"?book=1";
    const topic=(name:string,slug:string)=>link(name,BOOK_NODE+"/"+slug,uri+"#"+encodeURIComponent(slug));
    const sections=guideSections(catalog);
    for(const title of sections) guides.push(topic(title,headingAnchor(title)));
    guides.push(folder("图册与指南.md",BOOK_NODE,[
      ...bookSections(catalog).filter(title=>!sections.includes(title)).map(title=>topic(title,headingAnchor(title))),
      ...items.map(a=>topic("图册 · "+a.name+"  "+a.id,chapterAnchor(a.id,a.name))),
      link("下载单份 MD ↓",BOOK_NODE+"/downloads/README.md","#download-book"),
      download(BOOK_NODE,"离线图册和全部工程 ↓",catalog.handbook.bundle),
      ...catalog.handbook.bundle.manifest?[published(BOOK_NODE,"全库文件校验表 ↓",catalog.handbook.bundle.manifest)]:[],
    ],uri));
  }
  // A site is a direct child. Categories only filter the gallery on the right.
  background.push(...items.map(siteTree));
  const records=PUBLIC_RECORDS.map(({name,path})=>link(name,path,"/file/"+encodeURIComponent(path)));
  const studies=catalog?.studies??[];
  if(studies.length) {
    const href=PUBLIC_ASSETS_PATH+"?stage=study";
    const categories=[...new Set(studies.map(a=>a.category??"备选"))].map(c=>
      folder(c+" · 备选",STUDY_NODE+"/category/"+c,studies.filter(a=>(a.category??"备选")===c).map(siteTree),
        href+"&category="+encodeURIComponent(c)));
    const models=[...new Set(studies.filter(a=>a.blender).map(a=>a.category))];
    if(models.length) {
      const path=STUDY_NODE+"/model";
      const target=href+"&model=1";
      categories.push(folder("有 Blender 工程",path,models.map(c=>
        link(c+" · 有工程",path+"/category/"+c,target+"&category="+encodeURIComponent(c))),target));
    }
    records.push(folder("研究备选",STUDY_NODE,categories,href));
  }
  const sources=Object.entries(catalog?.sources??{}).filter(([,v])=>v[1].startsWith("https://"));
  if(sources.length)records.push(folder("资料出处",PUBLIC_DIR+"/sources",sources.map(([id,[label,url]])=>
    link(label+" ↗",PUBLIC_DIR+"/sources/"+id,url))));
  // These real Markdown pages stay selectable even while a new edition is being prepared.
  children.push(folder("制作记录",PUBLIC_DIR+"/records",records));
  return {name:"公共资产库",path:PUBLIC_DIR,type:"directory",navigation_href:PUBLIC_ASSETS_PATH,lazy:!catalog,children};
}

export function publicSelection(search:string,hash="") {
  const params=new URLSearchParams(search);
  const id=params.get("id");
  const category=params.get("category");
  if(params.get("book")==="1") {
    if(hash.length>1)try{return BOOK_NODE+"/"+decodeURIComponent(hash.slice(1));}catch{/* Invalid external hash. */}
    return BOOK_NODE;
  }
  if(id) {
    const suffix=["render","scout","view","space","room","instance"].find(k=>params.has(k));
    const path=PUBLIC_DIR+"/background/"+id+(suffix?"/"+(suffix==="space"?"room":suffix)+"/"+params.get(suffix):"");
    return params.has("state")?path+"/state/"+params.get("state"):path;
  }
  const group=params.get("stage")==="study"?STUDY_NODE+(params.get("model")==="1"?"/model":""):PUBLIC_DIR;
  if(category)return group===PUBLIC_DIR?PUBLIC_DIR+"/background":group+"/category/"+category;
  if(group!==PUBLIC_DIR)return group;
  const section=PUBLIC_SECTIONS.find(({id})=>id===params.get("section"));
  return section?PUBLIC_DIR+"/"+section.id:PUBLIC_DIR;
}

/** Expand just the actual ancestors, including virtual rooms not represented in the file tree. */
export function publicAncestors(tree:TreeNode,selected:string): string[] {
  if (tree.path===selected) {
    const single=tree.children?.find(child=>child.path.startsWith(selected+"/instance/"));
    if(single?.path.startsWith(selected+"/instance/"))return [tree.path,single.path];
    return tree.type==="directory"?[tree.path]:[];
  }
  for (const child of tree.children??[]) {
    const parents=publicAncestors(child,selected);
    if (parents.length || child.path===selected) return [tree.path,...parents];
  }
  return [];
}

export function searchEnvironments(items: Environment[], text: string, category: string, model: boolean): Environment[] {
  const terms = text.trim().toLowerCase().split(/\s+/);
  return items.filter(a => {
    if ((category && a.category !== category) || (model && !a.blender)) return false;
    const fields = [a.id, a.name, a.type, a.category, a.state, ...Object.values(a.spaces?.nodes??{}).map(n=>n.title+" "+n.kind),
      ...Object.values(a.spaces?.variants??{}).map(v=>v.title+" "+v.description), a.look, a.summary, a.route, a.light,
      a.intent, ...a.tags, ...a.anchors, ...a.adapt, ...a.refs.map(r => r.disc), ...a.views.map(v=>v.title+" "+v.note),
      ...a.layout?.structure?.rooms.map(r=>r.name+" "+r.features)??[]].join(" ").toLowerCase();
    return terms.every(s => fields.includes(s));
  });
}

export function discTime(ms: number): string {
  const sec = Math.floor(ms / 1000);
  return [Math.floor(sec / 3600), Math.floor(sec / 60) % 60, sec % 60].map(n => String(n).padStart(2, "0")).join(":")
    + "." + String(ms % 1000).padStart(3,"0");
}

/** Convert metric Blender Z-up to glTF Y-up, with a 36 mm sensor cropped to 16:9. */
export function modelView(cam: Survey["cameras"][number]) {
  const [x,y,z] = cam.target;
  const dx=cam.eye[0]-x, dy=cam.eye[1]-y, dz=cam.eye[2]-z;
  const range = Math.hypot(dx,dy,dz);
  // Directly above a target, atan2(0,-0) returns pi. Keep north at the top as in Blender.
  const azimuth = dx===0 && dy===0 ? 0 : Math.atan2(dx,-dy);
  return {
    orbit: `${azimuth}rad ${Math.acos(dz/range)}rad ${range}m`,
    target: `${x}m ${z}m ${-y}m`,
    field: `${2*Math.atan(10.125/cam.lens)*180/Math.PI}deg`,
  };
}
