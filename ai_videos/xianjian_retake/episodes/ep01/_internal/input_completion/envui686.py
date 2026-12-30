from code import *
c=ui/'components'
(c/'EnvironmentLibrary.tsx').write_text('''import {useState} from "react";
import {Link,useSearchParams} from "react-router-dom";
import {placeHref,angleHref,type Site,type Instance,type EnvironmentFile,type EnvironmentCard} from "../lib/continuity";
import "./EnvironmentLibrary.css";

const media=(f:EnvironmentFile)=>"/api/media?"+new URLSearchParams({path:f.path,v:f.sha256});
const cards=(i:Instance)=>i.areas.flatMap(a=>a.cards);
function Progress({list}:{list:EnvironmentCard[]}){
  const ready=list.reduce((n,c)=>n+c.count,0);
  return <div className="place-progress"><progress max={list.length*5} value={ready}/>
    <span>高清图 {ready}/{list.length*5}　验收 {list.filter(c=>c.accepted).length}/{list.length}</span></div>;
}
export function EnvironmentLibrary({drama,sites}:{drama:string;sites:Site[]}){
  const [q]=useSearchParams(),[term,filter]=useState(""),[gaps,showGaps]=useState(false);
  const site=sites.find(s=>s.id===q.get("site"));
  const instance=site?.instances.find(i=>i.id===q.get("instance"));
  const area=instance?.areas.find(a=>a.id===q.get("area"));
  const list=sites.flatMap(s=>s.instances),all=list.flatMap(cards);
  const home=placeHref(drama);
  if((q.has("site")&&!site)||(q.has("instance")&&!instance)||(q.has("area")&&!area))
    return <p role="alert">环境归属不匹配。<Link to={home}>返回场景背景</Link></p>;
  const match=(...parts:string[])=>parts.join(" ").toLowerCase().includes(term.trim().toLowerCase());
  const available=sites.filter(s=>s.instances.some(i=>i.areas.some(a=>a.cards.some(c=>
    (!gaps||c.count<5||c.invalid||!i.project.ready||!i.layout.ready)&&match(s.title,s.id,i.title,i.id,a.title,c.id,c.title)))));
  const selected=area?.cards||instance&&cards(instance)||site?.instances.flatMap(cards)||all;
  return <article className="place-library">
    <nav><Link to={home}>场景背景</Link>
      {site&&<> / <Link to={placeHref(drama,site.id)}>{site.title}</Link></>}
      {site&&instance&&<> / <Link to={placeHref(drama,site.id,instance.id)}>{instance.title}</Link></>}
      {area&&" / "+area.title}
    </nav>
    <h1>{area?.title||instance?.title||site?.title||"场景背景"}</h1>
    {!site?<p>{sites.length} 个地点　{list.length} 个实例　{list.filter(i=>i.project.ready).length} 份有效 Blender 工程　{new Set(all.map(c=>c.id)).size} 张机位卡</p>:
      <p>{site.title} · {instance?instance.areas.length+" 个区域":site.instances.length+" 个实例"}　{selected.length} 张机位卡</p>}
    <Progress list={selected}/>
    {!site?<><div className="place-tools"><input type="search" value={term} placeholder="搜索地点、状态、区域或机位" onChange={e=>filter(e.target.value)}/>
      <label><input type="checkbox" checked={gaps} onChange={e=>showGaps(e.target.checked)}/> 仅看缺件</label></div>
      {!available.length&&<p>没有匹配的地点</p>}
      <div className="place-grid">{available.map(s=>{
        const group=s.instances.flatMap(cards),pic=group.find(c=>c.count>0)?.cover||group[0].cover;
        return <section key={s.id}><Link to={placeHref(drama,s.id)}>
          {pic.ready&&<img src={media(pic)} loading="lazy" alt=""/>}<strong>{s.title}</strong>
          <small>{s.instances.length} 个实例 · {s.instances[0].areas.length} 个基准区域</small>
        </Link><Progress list={group}/><div className="place-chips">{s.instances.map(i=>
          <Link key={i.id} to={placeHref(drama,s.id,i.id)}>{i.title}{!i.project.ready?" · 工程异常":!i.layout.ready?" · 布局异常":" ↗"}</Link>)}</div></section>
      })}</div></>:site.instances.filter(i=>!instance||i===instance).map(i=>
        <section key={i.id} className="place-instance">
          <header><h2><Link to={placeHref(drama,site.id,i.id)}>{i.title}</Link></h2>
            <code>{i.id} · v{i.project.version}</code>
            {i.project.ready?<a href={media(i.project)} download={i.id+".blend"}>下载实例 Blender 工程</a>:<b>工程缺失或已变更</b>}
            {i.layout.ready?<a href={media(i.layout)} download={i.id+".json"}>布局文件</a>:<b>布局异常</b>}
          </header>
          <details><summary>工程路径与 SHA-256</summary><code>{i.project.path}</code><br/><code>{i.project.sha256}</code></details>
          {i.areas.filter(a=>!area||a===area).map(a=><section key={a.id}>
            <h3><Link to={placeHref(drama,site.id,i.id,a.id)}>{a.title}</Link> · {a.cards.length} 个机位</h3>
            <div className="place-grid">{a.cards.map(c=><section key={c.id}><Link to={angleHref(drama,i.id,c)}>
              {c.cover.ready&&<img loading="lazy" src={media(c.cover)} alt=""/>}<strong>{c.title}</strong>
              <small>{c.invalid?"文件异常":c.accepted?"已验收":c.count===5?"待校准与验收":"待补 "+(5-c.count)+" 张"} · 高清图 {c.count}/5{c.count===0?" · 显示母图":""}</small>
            </Link></section>)}</div>
          </section>)}
        </section>)}
  </article>;
}
''','utf8')
(c/'EnvironmentLibrary.css').write_text('''.place-library{max-width:1400px;margin:auto;padding:20px;color:var(--text);overflow-wrap:anywhere}
.place-library a{color:inherit;text-underline-offset:4px}
.place-library h1{margin:16px 0 6px;font-size:26px}
.place-library h2{margin:0;font-size:20px}
.place-library nav,.place-library small,.place-library details,.place-progress{font-size:13px;opacity:.86}
.place-library code{user-select:all;white-space:normal}
.place-progress,.place-tools,.place-instance header,.place-chips{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.place-progress progress{height:8px;accent-color:#239887;max-width:100%;width:150px}
.place-tools{margin:20px 0}
.place-tools input[type=search]{width:min(370px,100%);padding:10px;background:var(--bg-panel);border:1px solid var(--border);border-radius:8px;color:inherit}
.place-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,265px),1fr));gap:15px}
.place-grid>section,.place-instance{padding:14px;border:1px solid var(--border);border-radius:12px;background:var(--bg-panel)}
.place-grid>section>a{display:grid;gap:7px;text-decoration:none}
.place-grid>section:has(a:hover){border-color:var(--accent-strong)}
.place-grid img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px}
.place-grid .place-progress,.place-chips,.place-instance details{margin-top:10px}
.place-chips a,.place-instance header>a{font-size:13px;border-radius:6px;padding:6px 10px;background:#2398871c;text-decoration:none}
.place-instance{margin:22px 0}
.place-instance>section{margin:18px 0;border-top:1px solid var(--border)}
''','utf8')
edit(c/'ProductionCards.tsx',('import { assetSections,','import { EnvironmentLibrary } from "./EnvironmentLibrary";\nimport { placeHref, assetSections,'),('  if (params.get("deck") === "library")','''  if(params.get("deck")==="library" && params.get("kind")==="background"){
    if(book.siteError)return <p role="alert">环境库加载失败，请检查资产登记和服务连接。</p>;
    if(book.sites?.length)return <EnvironmentLibrary key={params.toString()} drama={drama} sites={book.sites}/>;
  }
  if (params.get("deck") === "library")'''),('download={(project.level||key)+".blend"}>下载整处 Blender 工程','download={key+".blend"}>下载实例 Blender 工程'),('同一地点的所有楼层和房间共用工程。','同一实例内的所有楼层和房间共用工程。'),('  const related=env?', '''  const place=book.sites?.find(s=>s.instances.some(i=>i.id===(locationParams.get("instance")||env?.instance)));
  const state=place?.instances.find(i=>i.id===(locationParams.get("instance")||env?.instance));
  const area=state?.areas.find(a=>a.cards.some(c=>c.id===card.id));
  const related=env?'''),('    {env?.instance && <SpaceReview','''    {place&&state&&area&&<nav><Link to={placeHref(drama)}>场景背景</Link> / <Link to={placeHref(drama,place.id)}>{place.title}</Link> / <Link to={placeHref(drama,place.id,state.id)}>{state.title}</Link> / <Link to={placeHref(drama,place.id,state.id,area.id)}>{area.title}</Link></nav>}
    {env?.instance && <SpaceReview'''))
edit(c/'AssetLibrary.tsx',('个地点工程','份实例工程'),('全部环境主页 · {homes.length} 处 · {entries.length} 个状态','全部环境主页 · {homes.length} 张机位卡 · {entries.length} 个状态与机位组合'),('      <input type="search" aria-label="筛选环境"','''      <p><a href={"/drama?"+new URLSearchParams({drama:"ai_videos/"+data.drama,deck:"library",kind:"background"})}>按地点、实例与区域浏览 ↗</a></p>
      <input type="search" aria-label="筛选环境"'''))

