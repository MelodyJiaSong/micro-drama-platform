import { useEffect, useRef, useState } from "react";
import { Link, Navigate, useSearchParams } from "react-router-dom";
import "./AssetLibrary.css";
import "./performance.css";
import { angleHref, assetVersion, cardHref, placeHref, registryHref, spaceHref, type Continuity } from "../lib/continuity";
import { useFileChanges } from "../lib/fileEvents";
import { navigationLabel } from "../lib/navigationLabel";

import {AssetChecklist,health,type FileState} from "./AssetChecklist";
type Ref={id:string};
type Home={instance:string;views:Record<string,Ref>;master:Ref;layout:Ref;blender:Ref;deck:string;card:string;title:string;status:string;missing?:string[];variants?:Record<string,Home>};
type Item = { fileState:FileState; id:string; category:string; subject:string; title:string; kind:string; status:string; path:string; sha256:string; slot:string; version:string; shot?:string; variant?:string };
type Pack = { missing?:string[]; expressions?:{id:string}; id:string; character:string; characterId:string; stage:string; costume:string; status:string; version:string; card?:{id:string}; voice?:{id:string}; portrait?:{id:string}; views?:{id:string} };
type Library = { shotIndex?:Pick<Item,"subject"|"title"|"path">[]; categories?:string[]; schemaVersion:typeof assetVersion; buildings?:Record<string,{site:string;state:string;title:string}>; environments?:Record<string,Home>; drama:string; dramas:string[]; packages:Pack[]; assets:Item[] };
const url = (a:Item) => "/api/media?path="+encodeURIComponent(a.path)+"&v="+a.sha256;
const labels:Record<string,string> = { card:"完整人物卡", voice:"声音样本", expressions:"三种表情", views:"正侧背", portrait:"定妆原照", plate:"实景空镜", blocking:"带景走位", overhead:"俯视机位" };
const states:Record<string,string> = { current:"在用", pending:"待补齐", retired:"已停用", source:"来源", candidate:"候选" };
function media(a:Item, large=false) {
  if(a.fileState!=="ready")return <span>{health[a.fileState]}</span>;
  if (a.kind==="image") return <img loading="lazy" src={url(a)} alt={a.title} />;
  if (a.kind==="audio") return large ? <audio controls src={url(a)} /> : <span>▶ 试听声音</span>;
  if (a.kind==="video") return <video controls={large} preload="metadata" src={url(a)} />;
  return <code>{a.path}</code>;
}
import type { CharacterSummary } from "../lib/characterDocuments";
function CharacterLinks({info}:{info:CharacterSummary}) {
  const url=(path:string)=>"/file/"+encodeURIComponent(path);
  return <section className="character-summary" aria-label="人物动作与技能">
    {info.production && <div><strong>制作验收</strong><span>个人技能 {info.production.skills}/{info.total}</span>
      {info.production.actionCount>0 && <span>人物动作 {info.production.actions}/{info.production.actionCount}</span>}</div>}
    <div><strong>个人技能</strong><span>替身动作通过 {info.motion} 项</span>
      <span>电影图组通过 {info.art} 项</span><span>本人批准 {info.accepted}/{info.total}</span></div>
    <p><Link to={url(info.main)}>人物主页</Link><Link to={url(info.skills)}>技能总览</Link>
      <Link to={url(info.actions)}>人物动作</Link><Link to={url(info.progress)}>逐项进度</Link>
      {info.review && <Link to={url(info.review)}>验收分项</Link>}
      {info.acting && <Link to={url(info.acting)}>表演与反例</Link>}</p>
  </section>;
}
export default function AssetLibrary({books={},onRetry,publications}:{books?:Record<string,Continuity>;onRetry?:()=>void;publications?:Map<string,CharacterSummary>}){
  const [q,set] = useSearchParams();
  const drama=q.get("drama")||"", category=q.get("category")||"角色";
  const asset=q.get("asset")||"";
  const shot=category==="镜头" && !asset ? q.get("subject")||"" : undefined;
  const redirectToSpaces=!!drama && category==="背景" && !q.has("asset");
  const [data,save]=useState<Library>(), [error,fail]=useState(""), [search,filter]=useState("");
  const [attempt,retry]=useState(0);
  const [preview,open]=useState<Item>();
  const dialog=useRef<HTMLDialogElement>(null);
  const owner = drama || data?.drama;
  useFileChanges(owner ? "ai_videos/"+owner+"/_internal/asset_registry.json" : null, () => retry(n=>n+1), 700);
  useEffect(()=>{ filter(""); open(undefined); },[drama,category,q.get("subject")]);
  useEffect(()=>{
    if(redirectToSpaces)return;
    const c=new AbortController();
    save(undefined);fail("");
    let timer: number | undefined;
    function load(canRetry:boolean){
      fetch("/api/asset-library?"+new URLSearchParams({drama,...(asset?{asset}:{category}),...(shot===undefined?{}:{subject:shot})}),{signal:c.signal,cache:"no-store"})
        .then(async r=>{
          if(canRetry && r.status===500 && r.headers.get("content-type")?.startsWith("text/plain")){
            if(!c.signal.aborted)timer=window.setTimeout(()=>load(false),2000);
            return;
          }
          if(!r.ok){
            const body=await r.json().catch(()=>null);
            throw Error(typeof body?.detail==="string" ? body.detail : "资产库读取失败（HTTP "+r.status+"），请稍后重试。");
          }
          const body=await r.json().catch(()=>{throw Error("资产库返回的数据格式异常，请重试。")});
          if(body?.schemaVersion!==assetVersion || !body.drama || (drama && body.drama!==drama) ||
            !Array.isArray(body.packages) || !Array.isArray(body.assets) || !Array.isArray(body.dramas)){
            throw Error("资产登记格式或剧目归属不符。");
          }
          if(!c.signal.aborted)save(body);
        })
        .catch(e=>{if(!c.signal.aborted)fail(e.message)});
    }
    load(true);
    return ()=>{c.abort();window.clearTimeout(timer)};
  },[drama,category,asset,shot,redirectToSpaces,attempt]);
  if(category==="背景" && !asset && (q.has("subject") || q.has("pack")))return <p role="alert">
    场景背景需按登记的地点与实例查看。<Link to={placeHref("ai_videos/"+drama)}>查看场景背景</Link></p>;
  if(redirectToSpaces)return <Navigate replace to={placeHref("ai_videos/"+drama)}/>;
  if(!data || (drama && data.drama !== drama))return <div className="asset-lib">
    <h1>资产库</h1>
    {error ? <><p role="alert">{error}</p><button onClick={()=>{retry(n=>n+1);onRetry?.()}}>重新加载</button></> : <div role="status">
      <progress aria-label="正在加载资产库" />
      <p>正在读取资产登记并核对文件，可能需要几秒钟…</p>
    </div>}
  </div>;
  const path="ai_videos/"+data.drama;
  if (category==="背景" && !q.has("asset"))return <Navigate replace to={placeHref(path)}/>;
  const byId=new Map(data.assets.map(a=>[a.id,a]));
  const homes=Object.values(data.environments??{});
  const entries=homes.flatMap(h=>[h,...Object.values(h.variants||{})]);
  const links=(h:Home)=>[...Object.values(h.views),h.blender,h.layout].filter(Boolean);
  const homeUrl=(h:Home)=>angleHref(path,h.instance,{deck:h.deck,id:h.card});
  const go=(params:Record<string,string>)=>"/asset-library?"+new URLSearchParams({drama:data.drama,...params});
  const single=byId.get(q.get("asset")||"");
  const isProject=(a:Item)=>a.category==="背景" && /\.blend$/i.test(a.path);
  const library=placeHref(path);
  if(single && isProject(single)){
    const owner=entries.find(h=>h.blender.id===single.id);
    const site=owner&&data.buildings?.[owner.instance]?.site;
    return owner&&site ? <Navigate replace to={spaceHref(path,site,owner.instance)}/>
      : <p>该工程未绑定当前实例。<a href={library}>查看在用环境</a></p>;
  }
  const choices=(data.shotIndex ?? data.assets.filter(a=>!isProject(a) && a.category===category)).filter(a=>(a.subject+" "+a.title+" "+a.path).toLowerCase().includes(search.trim().toLowerCase()));
  const names=new Map(choices.map(a=>[a.subject,a.title]));
  for (const p of data.packages) if (names.has(p.characterId)) names.set(p.characterId,p.character);
  const list=Array.from(names.entries());
  const subject = data.shotIndex ? shot || data.assets[0]?.subject || "" : q.has("subject") && !search ? q.get("subject")! :
    list.find(([id])=>id===q.get("subject"))?.[0] || list[0]?.[0];
  const items=data.assets.filter(a=>!isProject(a) && a.subject===subject && a.category===category);
  const publication=category==="角色" ? publications?.get(path+"/"+subject) : undefined;
  const packs=category==="角色"?data.packages.filter(p=>p.characterId===subject):[];
  const pack=q.has("pack") && !search ? packs.find(p=>p.id===q.get("pack")) :
    packs.find(p=>p.status==="current") || packs[0];
  const kind = category==="角色" ? "characters" : category==="道具" ? "props" : undefined;
  const reference = kind && books[path]?.groups.filter(group=>group.kind===kind)
    .flatMap(group=>group.cards.map(card=>({deck:group.id, card})))
    .find(({card})=>card.id===subject || card.origins?.some(dir=>items.some(item=>item.path.startsWith(dir+"/"))));
  const main=pack?[pack.card,pack.views,pack.expressions,pack.portrait,pack.voice].flatMap(link=>link&&byId.has(link.id)?[byId.get(link.id)!]:[]):[];
  const packRows=pack?(["portrait","views","expressions","card","voice"] as const).map(slot=>({
    name:slot==="expressions"?"开心、悲伤、愤怒":labels[slot],fileState:byId.get(pack[slot]?.id||"")?.fileState
  })):[];
  const owners=entries.filter(h=>links(h).some(r=>r.id===single?.id));
  function tile(a:Item){
    return <figure key={a.id}>
      <button disabled={a.fileState!=="ready"} onClick={()=>{open(a);dialog.current?.showModal()}}>{media(a)}</button>
      <figcaption>{states[a.status]} · {a.shot} {labels[a.slot]||a.path.split("/").pop()}<small title={a.sha256}>{a.id} · {a.sha256.slice(0,10)}</small>{!single&&<a href={go({category:a.category,subject:a.subject,asset:a.id})}>原件主页 ↗</a>}</figcaption>
    </figure>
  }
  return <div className="asset-lib">
    <header><h1>资产库</h1><select value={data.drama} onChange={e=>set({drama:e.target.value})}>{data.dramas.map(d=><option key={d} value={d}>{navigationLabel(d)}</option>)}</select>
    <span>{single?"原件主页":
      category!=="角色"?category+" · "+choices.length+" 件":<>人物包 · {data.packages.length} 套登记 · {data.packages.filter(p=>p.status==="current"&&p.missing?.length===0&&[p.card,p.portrait,p.views,p.expressions,p.voice].every(r=>r&&byId.get(r.id)?.fileState==="ready")).length} 套验收完成 · {data.packages.filter(p=>p.missing?.length).length} 套待验收</>}</span></header>
    {q.has("asset") ? single ? <article className="asset-single">
      <Link to={single.category==="背景" ? library : registryHref(path,single.category,single.subject)}>← {single.category} · {single.subject}</Link>
      <h2>{single.title} · {labels[single.slot]||single.slot}</h2>
      {owners.map(owner=><p key={owner.card+owner.instance}><a href={homeUrl(owner)}>所属环境 · {owner.title} · {data.buildings?.[owner.instance]?.state} ↗</a></p>)}
      <AssetChecklist rows={[{name:single.version+" · "+states[single.status],fileState:single.fileState}]} pending={[]}/>
      {tile(single)}
      {single.category!=="背景"&&single.fileState==="ready"&&single.path.endsWith(".blend")&&<a href={url(single)} download>下载 Blender 工程</a>}
      <code>{single.path}</code><code>SHA-256　{single.sha256}</code>
    </article>:<p role="alert">没有该资产编号</p> : <>
    <div className="asset-layout">
      <input type="search" aria-label="搜索当前类别" placeholder="搜索编号、名称、文件" value={search} onChange={e=>filter(e.target.value)}/>
      {search.trim() && <div className="asset-matches">{list.length} 项匹配
        {list.slice(0,30).map(([id,name])=><Link key={id} to={registryHref(path,category,id)}
          onClick={()=>filter("")}>{navigationLabel(name,data.drama)} · {id}</Link>)}
        {list.length>30 && <small>显示前 30 项，请继续输入关键词缩小范围</small>}
      </div>}
      <article>{search.trim() && data.shotIndex ? null : (q.has("subject")&&!search&&!names.has(subject))||(q.has("pack")&&!search&&pack?.id!==q.get("pack"))?"未找到对应资产或版本":!items.length ? "没有匹配的资产" : <>
        <h2>{pack?.character || items[0].title}　<small>{items.length} 份</small></h2>
        {publication && <CharacterLinks info={publication} />}
        {reference && <Link to={cardHref(path,reference.deck,reference.card.id)}>
          {category==="角色" ? "试镜、对白与参考资料" : "原作与参考资料"} ↗</Link>}
        {!pack&&<AssetChecklist rows={items.filter(a=>a.status==="current"||!items.some(i=>i.status==="current")).map(a=>({name:labels[a.slot]||a.version,fileState:a.fileState}))} pending={category==="角色"?["缺少角色包"]:[]}
          href={go({category,subject})}/>}
        {packs.map(p=><button key={p.id} aria-pressed={p===pack} onClick={()=>set({drama:data.drama,category,subject,pack:p.id})}>{p.stage} · {p.costume} · {p.version}</button>)}
        {pack && <AssetChecklist rows={packRows} pending={pack.missing||[]} accepted={pack.status==="current"} href={go({category,subject,pack:pack.id})}/>}
        {pack ? <><p>{states[pack.status]} · {pack.id}　{pack.status==="pending" ? "仅供核对，禁止提交。" : "同包绑定人物卡和声样，只有发言时才上传声样。"}</p>
        <div className="asset-main">{main.map(tile)}</div><h3>来源与其他版本</h3></> :
        category==="角色" && <p>尚无可用角色包，候选素材不能直接交给镜头。</p>}
        <div className="asset-grid">{items.filter(a=>!main.includes(a)).map(tile)}</div>
      </>}</article>
    </div>
    </>}
    <dialog ref={dialog} onClose={()=>open(undefined)} onClick={e=>{if(e.target===dialog.current) dialog.current.close()}}>
      <button onClick={()=>dialog.current?.close()}>关闭 ×</button>
      {preview && <>{media(preview,true)}<p>{preview.path}</p><small>SHA-256　{preview.sha256}</small></>}
    </dialog>
  </div>
}
