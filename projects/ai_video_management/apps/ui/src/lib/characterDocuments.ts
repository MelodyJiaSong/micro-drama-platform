import { useEffect, useMemo, useState } from "react";
import { fetchFile } from "../api";
import type { TreeNode } from "../types";
import { useFileChanges } from "./fileEvents";

const world = "/2_世界观人设/characters/";
const assets = "/stages/continuity/library/角色/";
const publication = "ai_videos/xianjian_retake";
const indexFile = publication + world + "_internal/人物文档导航.json";
const labels: Record<string,string> = {
  actions: "人物动作", skills: "个人技能", Unity: "替身预演与工程", ref: "实机对照",
  cinema: "电影图组", _internal: "内部资料（无需阅读）", performance: "动作制作",
  renders: "逐帧输出", stills: "出图记录", takes: "实机采集", reviews: "独立复审",
  views: "人物视图", angles: "多机位", sequence: "连续关键帧", geometry: "空间标定",
};

function kind(name: string): TreeNode["type"] {
  if (/\.(png|jpe?g|webp)$/i.test(name)) return "image";
  if (/\.(mp4|webm)$/i.test(name)) return "video";
  if (/\.(mp3|wav)$/i.test(name)) return "audio";
  return "file";
}
function fileLabel(parts: string[], role: string) {
  const last = parts[parts.length - 1];
  if (last === role + ".md") return "人物主页 · " + role.split("_").slice(1).join("_");
  if (last === "README.md" && parts.length === 2) return parts[0] === "skills" ? "技能总览" : "动作总览";
  if (/^k\d+_.*\.md$/.test(last)) return last.slice(0,-3).replace(/^k\d+_/, "") + " · 动作卡";
  return last.replace(/\.md$/, "");
}

export interface Proof { path: string; key: string }
export interface PublishedPerformance {
  name:string; character:string; id:string; version:string; motion:string; art:string;
  technical:string; signed:string[]; lead:string; reference:string; rate:number;
  moments?:Record<string,string>; productionPassed?:boolean;
}
// Frozen versions moved down one directory after signing. Preserve the files and resolve
// relative links from their former location. The file URL and highlighted row stay unchanged.
export function documentLinkBase(path: string): string {
  if (!path.startsWith(publication+world)) return path;
  const match = /\/(?:ref\/_internal\/冻结实录|_internal\/检查\/\w+\/历史\/(?:工程|导出)检查)_[a-f0-9]{10,64}\.md$/.test(path);
  if (!match) return path;
  const parts=path.split("/");
  parts.splice(-2,1);
  return parts.join("/");
}
export interface CharacterSummary {
  main:string; skills:string; actions:string; progress:string;
  total:number; accepted:number; motion:number; art:number;
  review?:string; acting?:string;
  production?:{skills:number; actions:number; actionCount:number};
}
type Documents = {
  groups: Map<string, TreeNode[]>;
  files: string[];
  proofs: Map<string, Proof>;
  roles: Map<string, CharacterSummary>;
  cards: Map<string, PublishedPerformance>;
  reviewBases: Map<string,string>;
};

// The generated list contains the published character documents and their version history.
// It can add files beneath a registered role, never roles, packages or arbitrary routes.
export function characterFiles(drama: string, input: unknown): Documents {
  const groups = new Map<string, TreeNode[]>();
  const files = new Set<string>();
  const proofs = new Map<string, Proof>();
  const roles = new Map<string, CharacterSummary>();
  const cards = new Map<string, PublishedPerformance>();
  const reviewBases = new Map<string,string>();
  if (!input || typeof input !== "object" || Array.isArray(input)) throw Error("人物文档导航格式有误");
  for (const [role, entry] of Object.entries(input)) {
    if (!/^c[0-9]+_[^\\/:?#]+$/u.test(role) || !entry || typeof entry !== "object") continue;
    const rows:unknown[] = Array.isArray(entry) ? entry : [];
    if (entry.folders && typeof entry.folders === "object") {
      for (const [folder, leaves] of Object.entries(entry.folders)) {
        if (!Array.isArray(leaves)) continue;
        for (const leaf of leaves) {
          if (typeof leaf === "string") rows.push(folder+"/"+leaf);
          else if (Array.isArray(leaf)) rows.push([folder+"/"+leaf[0],leaf[1]]);
        }
      }
    }
    const subject = drama + assets + role.split("_")[0];
    const dir = world.slice(1) + role + "/";
    const folders = new Map<string,TreeNode[]>();
    const headings = new Map<string,TreeNode>();
    const roots: TreeNode[] = [];
    for (const row of rows) {
      const [rel, bucket] = Array.isArray(row) ? row : [row];
      if (typeof rel !== "string" || /[\\:?#\x00-\x1f]/.test(rel) ||
          rel.split("/").some(p => !p || p === "." || p === "..")) continue;
      const inside = rel.startsWith(dir);
      const reference = rel.startsWith(world.slice(1) + "_internal/casting/") ||
        rel.startsWith("2_世界观人设/_internal/asset_library/" + role.split("_")[0] + "/");
      if (!inside && !(reference && kind(rel) === "image")) continue;
      const path = drama + "/" + rel;
      if (files.has(path)) continue;
      if (bucket !== undefined) {
        if (!inside || typeof bucket !== "string" || !/^[0-9a-f]{2}$/.test(bucket) ||
            !/\.(tsv|diff|log|dat|py)$|\/SHA256SUMS$/.test(rel)) continue;
        proofs.set(path, { path: drama + "/" + dir + "_internal/performance/_internal/阅读/" + bucket + ".json", key: rel });
      } else if (!/\.(md|jsonl?|toml|ya?ml|txt|mp4|webm|png|jpe?g|webp|wav|mp3|zip)$/i.test(rel)) continue;
      files.add(path);
      const parts = inside ? rel.slice(dir.length).split("/") : ["造型依据图", rel.split("/").at(-1)!];
      let parent = roots, base = subject + "/documents";
      for (const part of parts.slice(0,-1)) {
        base += "/" + part;
        const known = folders.get(base);
        if (known) { parent = known; continue; }
        const children: TreeNode[] = [];
        const folder:TreeNode = {type:"directory", name: labels[part] ?? part.replace(/^(k\d+)_/, "$1 · "),
          path:base, children};
        parent.push(folder);
        headings.set(base,folder);
        folders.set(base, children);
        parent = children;
      }
      const heading = headings.get(base);
      if (heading && parts.length === 3 && /^k\d+_/.test(parts[1]) && parts[2] === parts[1]+".md") {
        heading.path = path;
        heading.navigation_href = "/file/" + encodeURIComponent(path);
        heading.lifetime = "persistent";
        const card = entry.cards?.[parts[1]];
        if (card && typeof card === "object" && typeof card.name === "string" &&
            /^\w+$/.test(card.version) && Array.isArray(card.signed)) cards.set(path,card);
      } else parent.push({type:kind(path), path, name:fileLabel(parts, role), lifetime:"persistent"});
    }
    const rank = (node: TreeNode) => {
      if (node.name.startsWith("人物主页")) return 0;
      if (node.name === "技能总览" || node.name === "动作总览") return 1;
      if (node.name === "个人技能") return 2;
      if (node.name === "人物动作") return 3;
      if (node.name === labels._internal) return 9;
      if (node.path.endsWith(".md")) return 4;
      return node.children ? 5 : 6;
    };
    const order = (a:TreeNode,b:TreeNode) => rank(a)-rank(b) || a.name.localeCompare(b.name,"zh-CN",{numeric:true});
    for (const rows of [roots, ...folders.values()]) rows.sort(order);
    // Each signed report keeps its URL and sidebar row. Its evidence resolves
    // from the byte-identical snapshot, even after the working TSV was updated.
    for (const [rel,digest] of Object.entries(entry.reviewBases ?? {})) {
      if (!/^_internal\/performance\/reviews\/[a-zA-Z0-9_-]+\/[a-zA-Z0-9_-]+\.md$/.test(rel) ||
          typeof digest!=="string" || !/^[0-9a-f]{64}$/.test(digest)) continue;
      const source=drama+"/"+dir+rel;
      const snapshot=source.slice(0,source.lastIndexOf("/"))+"/_internal/记录/"+digest+"/output.md";
      if (files.has(source) && files.has(snapshot)) reviewBases.set(source,snapshot);
    }
    if (roots.length) {
      groups.set(subject, roots);
      const prefix = drama+"/"+dir;
      const main = prefix+role+".md", skills=prefix+"skills/README.md", actions=prefix+"actions/README.md";
      const progress = prefix+"skills/制作进度.md";
      if ([main,skills,actions,progress].every(k=>files.has(k))) {
        const spells = [...cards.entries()].filter(([k])=>k.startsWith(prefix+"skills/"));
        const moves = [...cards.entries()].filter(([k])=>k.startsWith(prefix+"actions/"));
        const review = prefix+"actions/验收分项.md", acting=prefix+"actions/表演与反例.md";
        const measured = [...spells,...moves].every(([,c])=>typeof c.productionPassed==="boolean");
        roles.set(drama+"/"+role.split("_")[0],{main,skills,actions,progress,total:spells.length,
          review:files.has(review)?review:undefined,acting:files.has(acting)?acting:undefined,
          production:files.has(review) && measured && (spells.length+moves.length)>0 ? {
            skills:spells.filter(([,c])=>c.productionPassed).length,
            actions:moves.filter(([,c])=>c.productionPassed).length, actionCount:moves.length,
          }:undefined,
          accepted:spells.filter(([k])=>entry.approved?.includes(k)).length,
          motion:spells.filter(([,c])=>c.motion==="通过").length,art:spells.filter(([,c])=>c.art==="通过").length});
      }
    }
  }
  return {groups, files:[...files], proofs, roles, cards, reviewBases};
}

export function attachDocuments(node:TreeNode, groups:Documents["groups"]):TreeNode {
  if (!groups.size) return node;
  const rows = groups.get(node.path);
  if (rows && node.navigation_href?.startsWith("/asset-library?"))
    return {...node,type:"directory",children:[...(node.children ?? []),...rows]};
  if (!node.children?.length) return node;
  const children = node.children.map(c=>attachDocuments(c,groups));
  return children.every((v,i)=>v===node.children![i]) ? node : {...node,children};
}

export function useCharacterFiles(tree:TreeNode|null, current:string) {
  const [rev, refresh] = useState(0);
  const [docs, setDocs] = useState(()=>characterFiles(publication,{}));
  const [settled, setSettled] = useState(false);
  const enabled = useMemo(()=>{
    function visible(node:TreeNode):boolean {
      if (node.path === publication + assets.slice(0,-1)) return true;
      return !!node.children?.some(visible);
    }
    return current.startsWith(publication+"/2_世界观人设/") || !!(tree && visible(tree));
  },[tree,current]);
  useFileChanges(enabled ? indexFile : null, ()=>refresh(n=>n+1),600);
  useEffect(()=>{
    if (!enabled) return;
    let live = true;
    fetchFile(indexFile).then(f => {
      if (live) setDocs(characterFiles(publication,JSON.parse(f.content)));
    }).catch(err=>{if(live) console.warn("人物文档索引读取失败",err);})
      .finally(()=>{if(live) setSettled(true);});
    return ()=>{live=false;};
  },[enabled,rev]);
  const navigation = useMemo(()=>tree && attachDocuments(tree,docs.groups),[tree,docs]);
  // A cold deep link must resolve the published proof before the file reader
  // chooses an endpoint. During subsequent refreshes keep the open reader.
  const pending = !settled && current.startsWith(publication + world);
  return {navigation,pending,files:docs.files,proof:docs.proofs.get(current),roles:docs.roles,card:docs.cards.get(current),
    reviewBase:docs.reviewBases.get(current)};
}
