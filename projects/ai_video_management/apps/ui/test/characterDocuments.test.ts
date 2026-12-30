import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { attachDocuments, characterFiles, documentLinkBase, useCharacterFiles } from "../src/lib/characterDocuments";
import { fetchFile } from "../src/api";
import { collectFilePaths, resolveLink } from "../src/lib/linkResolver";
import type { TreeNode } from "../src/types";

const drama = "ai_videos/test";
const root = "2_世界观人设/characters/c1_示例/";
const prefix = drama + "/stages/continuity/library/角色/c1";
const card = root + "c1_示例.md";
const subject: TreeNode = {
  type: "directory", name:"示例 · c1", path:prefix, navigation_href:"/asset-library?drama=test&subject=c1",
  children:[{name:"已登记造型", type:"file", path:prefix+"/look", navigation_href:"/asset-library?drama=test&package=look"}],
};
const base:TreeNode = {type:"directory",name:"人物",path:"/library",children:[subject]};

let notify: () => void;
vi.mock("../src/lib/fileEvents",()=>({useFileChanges: (_p:string, cb:()=>void)=>{notify=cb;}}));
vi.mock("../src/api",()=>({fetchFile:vi.fn()}));
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.mocked(fetchFile).mockReset();});

describe("character deep links",()=>{
  it("preserves the signed table for a review and resolves prior reports only for the same reviewer",()=>{
    const show="ai_videos/xianjian_retake", digest="b".repeat(64);
    const dir="_internal/performance/reviews/observer/";
    const original=dir+"first.md", copy=dir+"_internal/记录/"+digest+"/output.md";
    const list=characterFiles(show,{"c1_示例":{
      folders:{[root+dir.slice(0,-1)]:["first.md","second.md"],[root+dir+"_internal/记录/"+digest]:["output.md"]},
      reviewBases:{[original]:digest,[dir+"second.md"]:"c".repeat(64)},
    }});
    const start=show+"/"+root;
    expect(list.reviewBases.get(start+original)).toBe(start+copy);
    expect(list.reviewBases.has(start+dir+"second.md")).toBe(false);
    const currentFile=start+dir+"_internal/记录/"+"f".repeat(64)+"/output.md";
    const isKnown=(p:string)=>list.files.includes(p) || p===start+dir+"table.tsv";
    expect(resolveLink({currentFile,href:"first.md#history",isKnown})).toMatchObject({kind:"internal",path:start+original,hash:"#history"});
    expect(resolveLink({currentFile,href:"table.tsv",isKnown}).kind).toBe("broken");
    expect(resolveLink({currentFile:currentFile.replace("observer","other"),href:"first.md",isKnown}).kind).toBe("broken");
  });
  it("waits for the proof map before opening a raw table, but does not unmount on refresh",async()=>{
    const rel = root+"actions/k2000_核验/记录.tsv";
    const file="ai_videos/xianjian_retake/"+rel;
    type Index = Awaited<ReturnType<typeof fetchFile>>;
    let finish!: (data:Index)=>void;
    vi.mocked(fetchFile).mockImplementation(()=>new Promise<Index>(resolve=>{finish=resolve;}));
    const {result,rerender}=renderHook((path:string)=>useCharacterFiles(null,path),{initialProps:file});
    expect(result.current.pending).toBe(true);
    expect(result.current.proof).toBeUndefined();
    await act(async()=>finish({content:JSON.stringify({"c1_示例":[[rel,"ea"]]})} as Index));
    await waitFor(()=>expect(result.current.pending).toBe(false));
    expect(result.current.proof?.path).toContain("/阅读/ea.json");
    act(()=>notify());
    expect(fetchFile).toHaveBeenCalledTimes(2);
    expect(result.current.pending).toBe(false);
    expect(result.current.proof?.key).toBe(rel);
    rerender("ai_videos/test/README.md");
    expect(result.current.pending).toBe(false);
  });
  it("leaves other pages available and does not block direct text after an index failure",async()=>{
    vi.spyOn(console,"warn").mockImplementation(()=>{});
    vi.mocked(fetchFile).mockRejectedValueOnce(Error("missing"));
    const {result,rerender}=renderHook((path:string)=>useCharacterFiles(null,path),{initialProps:"ai_videos/test/README.md"});
    expect(result.current.pending).toBe(false);
    expect(fetchFile).not.toHaveBeenCalled();
    rerender("ai_videos/xianjian_retake/"+card);
    expect(result.current.pending).toBe(true);
    await waitFor(()=>expect(result.current.pending).toBe(false));
    expect(result.current.proof).toBeUndefined();
  });
});

describe("published character documents",()=>{
  it("resolves signed history at its original directory without redirecting adjacent files",()=>{
    const page="ai_videos/xianjian_retake/"+root+"skills/k1007_示例/";
    expect(documentLinkBase(page+"ref/_internal/冻结实录_0123456789ab.md"))
      .toBe(page+"ref/冻结实录_0123456789ab.md");
    expect(documentLinkBase(page+"_internal/检查/b08/历史/工程检查_0123456789.md"))
      .toBe(page+"_internal/检查/b08/工程检查_0123456789.md");
    for(const file of [page+"ref/_internal/冻结实录_草案.md",page+"ref/冻结实录.md",
      "ai_videos/test/"+root+"skills/k1007_示例/ref/_internal/冻结实录_0123456789ab.md"])
      expect(documentLinkBase(file)).toBe(file);
  });
  it("opens a published action directly on its folder, with only one entry per deep link",()=>{
    const key="k1001_招式";
    const folder=root+"skills/"+key;
    const info={name:"招式",version:"v1",rate:50,motion:"通过",art:"未审",signed:[]};
    const docs=characterFiles(drama,{"c1_示例":{
      folders:{[root.slice(0,-1)]:["c1_示例.md"],[root+"skills"]:["README.md","制作进度.md"],
        [root+"actions"]:["README.md"],[folder]:[key+".md","版本记录.md"],[folder+"/ref"]:["证据.png",["实测.tsv","fa"]]},
      cards:{[key]:info},
    }});
    const target=drama+"/"+folder+"/"+key+".md";
    const role=attachDocuments(base,docs.groups).children![0];
    const skill=role.children!.find(c=>c.name==="个人技能")?.children!.find(c=>c.path===target);
    expect(skill?.type).toBe("directory");
    expect(skill?.navigation_href).toBe("/file/"+encodeURIComponent(target));
    expect(skill?.children?.map(c=>c.path)).not.toContain(target);
    expect(docs.cards.get(target)).toEqual(info);
    expect(docs.roles.get(drama+"/c1")).toMatchObject({total:1,art:0,motion:1,accepted:0});
    expect(docs.roles.get(drama+"/c1")?.production).toBeUndefined();
    expect(docs.roles.get(drama+"/c1")?.review).toBeUndefined();
  });
  it("shows only navigable summaries and keeps production checks separate from human decisions",()=>{
    const skill="k1001_个人", action="k2001_人物";
    const info={name:"动作",version:"v1",rate:50,motion:"通过",art:"通过",signed:["image.png"]};
    const role={"c1_示例":{
      folders:{[root.slice(0,-1)]:["c1_示例.md"],[root+"skills"]:["README.md","制作进度.md"],
        [root+"actions"]:["README.md","验收分项.md","表演与反例.md"],
        [root+"skills/"+skill]:[skill+".md"],[root+"actions/"+action]:[action+".md"]},
      cards:{[skill]:{...info,productionPassed:true},[action]:{...info,productionPassed:false}},
    }};
    const docs=characterFiles(drama,role), details=docs.roles.get(drama+"/c1")!;
    expect(details.production).toEqual({skills:1,actions:0,actionCount:1});
    expect(details.accepted).toBe(0);
    expect(details.review).toBe(drama+"/"+root+"actions/验收分项.md");
    expect(details.acting).toBe(drama+"/"+root+"actions/表演与反例.md");
    expect(docs.files).toContain(details.review);
    expect(docs.files).toContain(details.acting);
    const {cards,...entry}=role["c1_示例"];
    const incomplete=characterFiles(drama,{"c1_示例":{...entry,cards:{...cards,[action]:info}}});
    expect(incomplete.roles.get(drama+"/c1")?.production).toBeUndefined();
  });
  it("puts links under the existing subject and keeps the package, direct paths and view readers",()=>{
    const file = root + "skills/k1001_招式/Unity/v1/";
    const proof = file + "记录.tsv";
    const docs = characterFiles(drama,{"c1_示例":[card,card,root+"skills/README.md",file+"动作.mp4",file+"帧.png",file+"开包.zip",[proof,"fa"]]});
    const projected = attachDocuments(base,docs.groups);
    const role = projected.children![0];
    expect(role.children!.map(n=>n.name)).toEqual(["已登记造型","人物主页 · 示例","个人技能"]);
    expect(role.children![2].children![0].name).toBe("技能总览");
    expect(role.children![2].children![1].name).toBe("k1001 · 招式");
    expect(subject.children).toHaveLength(1);
    expect(docs.files.length).toBe(6);
    expect(collectFilePaths(projected)).toEqual(expect.arrayContaining(docs.files));
    expect(docs.proofs.get(drama+"/"+proof)).toEqual({key:proof,path:drama+"/"+root+"_internal/performance/_internal/阅读/fa.json"});
  });
  it("does not publish unknown subjects or accept traversal, arbitrary routes or unchecked records",()=>{
    const docs = characterFiles(drama,{"c1_示例":[root+"../../private.txt","/file/example",root+"bad\\path.md",
      root+"p.log",[root+"r.tsv","../../ff"],"2_世界观人设/characters/c2_另一个/page.md","https://example.org/"],
      "c2_另一个":["2_世界观人设/characters/c2_另一个/page.md"]});
    expect(docs.groups.has(prefix)).toBe(false);
    expect(attachDocuments(base,docs.groups)).toBe(base);
    expect(docs.proofs.size).toBe(0);
    expect(docs.files.length).toBe(1);
  });
});
