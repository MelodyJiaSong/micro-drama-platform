import {useRef,useState} from "react";
import {Link,useSearchParams} from "react-router-dom";
import {dramaKey,registryHref,spaceChildren,spacePath,spaceHref,type SpatialTree,placeHref,angleHref,type Site,type Instance,type EnvironmentFile,type EnvironmentCard} from "../lib/continuity";
import "./EnvironmentLibrary.css";

const media=(f:EnvironmentFile)=>"/api/media?"+new URLSearchParams({path:f.path,v:f.sha256});
const cards=(i:Instance)=>i.areas.flatMap(a=>a.cards);
function CameraCommand({commands}:{commands:NonNullable<Instance["commands"]>}) {
  const [q]=useSearchParams();
  const [idx,choose]=useState(()=>q.has("camera")||q.has("pose")
    ? commands.findIndex(c=>c.card===q.get("camera") && c.pose===(q.get("pose")??"closed")) : 0);
  const [copied,remember]=useState("");
  const line=commands[idx]?.command;
  const sections=commands.some(item=>item.pose.startsWith("view-"))
    ? commands.filter(item=>item.pose==="closed") : [];
  const options=commands.map(({label},i)=><option value={i} key={i}>{label}</option>);
  return <div className="place-command">
    <label>在本机 Blender 打开
      <select value={idx} onChange={e=>choose(Number(e.target.value))}>
        {!line && <option value={-1} disabled>请重新选择机位</option>}
        {sections.length ? sections.map(({label,card})=><optgroup key={card} label={label}>
          {options.filter((_,i)=>commands[i].card===card)}
        </optgroup>) : options}
      </select>
    </label>
    {!line ? <span role="alert">此实例不含指定机位或动作。</span> : <><button onClick={async()=>{
      try { await navigator.clipboard.writeText(line); remember(line); }
      catch { window.prompt("复制命令后在 PowerShell 运行",line); }
    }}>{copied===line?"已复制":"复制 PowerShell 命令"}</button>
    <details><summary>显示命令</summary><code>{line}</code></details></>}
  </div>
}
function InnFloorGuide({state,drama}:{state:Instance;drama:string}){
  const [params]=useSearchParams();
  const camera=params.get("camera");
  const choices=state.floorMaps??[];
  const [level,setLevel]=useState(()=>choices.find(f=>f.pins.some(p=>p.card===camera))?.level??1);
  const [marked,setMarked]=useState(true);
  const dialog=useRef<HTMLDialogElement>(null);
  const floor=choices.find(f=>f.level===level)??choices[0];
  if(!floor)return null;
  const local=cards(state);
  const image="/api/media?"+new URLSearchParams({path:floor.path,v:floor.sha256});
  const title=floor.level===1?"一楼":"二楼";
  const locations=floor.pins.map((pin,i)=>({...pin,number:i+1,title:pin.card==="inn"?"门前与院落":pin.title,
    link:local.find(card=>card.id===pin.card)}));
  function map(enlarged:boolean){
    return <div className="inn-map">
      {enlarged?<img src={image} alt={title+"整层剖面大图"}/>:
        <button className="inn-base" onClick={()=>dialog.current?.showModal()} aria-label={"放大"+title+"整层剖面"}>
          <img src={image} alt={title+"整层剖面"}/>
        </button>}
      {marked&&locations.map(({card,link,number,x,y,title:room,extension})=>{
        const point={left:(x*100)+"%",top:"clamp(14px, "+(y*100)+"%, calc(100% - 14px))"};
        const alt=(extension?"补景 · ":"")+room;
        const content=<><b>{number}</b><span>{room}</span></>;
        return link ? <Link className="inn-pin" data-extra={extension} style={point} title={alt} key={card}
          aria-label={"查看"+alt} to={angleHref(drama,state.id,link)}>{content}</Link> :
          <span className="inn-pin inn-inherited" style={point} key={card} title={alt}>{content}</span>;
      })}
    </div>;
  }
  return <section className="inn-views" aria-label="整栋空间导航">
    <header><strong>整栋剖面</strong>
      <div role="group" aria-label="选择楼层">{choices.map(f=><button key={f.level}
        aria-pressed={floor.level===f.level} onClick={()=>setLevel(f.level)}>{f.level===1?"一楼":"二楼"}</button>)}</div>
      <small>上北下南 · 左西右东</small>
      <button onClick={()=>setMarked(!marked)} aria-pressed={marked}>{marked?"隐藏标记":"显示标记"}</button>
      <button onClick={()=>dialog.current?.showModal()}>放大</button>
    </header>
    {map(false)}
    <div className="inn-index">
      {locations.map(({card,title:room,link,number,extension})=>{
        const label=number+" · "+room+(extension?"（补景）":"");
        return link?<Link to={angleHref(drama,state.id,link)} key={card}>{label}</Link>:<span key={card}>{label}</span>;
      })}
    </div>
    <footer>点击房间名称进入资产页。{locations.some(p=>!p.link)?"灰色标记为沿用的空间，本实例只单独登记变动区域。":""}
      <Link to={spaceHref(drama,"yuhang",state.id,floor.camera)+"&pose=view-floor"}>定位到 Blender {title}剖面 ↗</Link>
    </footer>
    <dialog ref={dialog} aria-label="整层剖面大图" onClick={e=>{if(e.target===dialog.current)dialog.current.close()}}>
      <header><strong>{title} · {state.title}</strong>
        <button onClick={()=>setMarked(!marked)}>{marked?"隐藏标记":"显示标记"}</button>
        <button onClick={()=>dialog.current?.close()}>关闭</button>
      </header>{map(true)}
    </dialog>
  </section>;
}

function Progress({list}:{list:EnvironmentCard[]}){
  const ready=list.reduce((n,c)=>n+c.count,0);
  if (!list.length) return <div className="place-progress">尚无机位</div>;
  const reviews=list.filter(c=>c.fieldReviewed!=null);
  return <div className="place-progress"><progress max={list.length*5} value={ready}/>
    <span>高清图 {ready}/{list.length*5}</span>
    {reviews.length>0&&<span>实机复核 {reviews.filter(c=>c.fieldReviewed).length}/{reviews.length}</span>}
    <span>正式验收 {list.filter(c=>c.accepted).length}/{list.length}</span></div>;
}
export function EnvironmentLibrary({drama,sites,tree}:{drama:string;sites:Site[];tree:SpatialTree}){
  const [q]=useSearchParams(),[term,filter]=useState("");
  const {nodes}=tree, home=placeHref(drama);
  const ids=Object.keys(nodes), root=spaceChildren(tree,null)[0];
  const bad=<p role="alert">空间或实例归属不匹配。<Link to={home}>返回场景背景</Link></p>;
  const requested=q.get("instance");
  const download=(instance:string,file:EnvironmentFile)=>"/api/environment-file?"+new URLSearchParams({
    drama:dramaKey(drama),instance,path:file.path,v:file.sha256
  });
  if(q.has("site") || q.has("area"))return bad;
  const id=q.get("space")??root,n=nodes[id];
  if(!n || !ids.includes(id))return bad;
  const site=sites.find(s=>s.id===n.site);
  if (site && id !== site.id && !requested) return bad;
  const state=site?.instances.find(i=>i.id===(requested??n.site));
  if((q.has("instance")||n.site)&&!state)return bad;
  const base=site?.instances.find(i=>i.id===n.site);
  const sitePage = site?.id === id && !requested;
  const projectPage=site?.id===id && !!requested;
  const current=state&&site?nodes[site.id].states[state.id]:undefined;
  const owned=state?.areas.find(a=>a.id===n.area);
  const local=owned||base?.areas.find(a=>a.id===n.area);
  const path=spacePath(tree,id);
  const href=(k:string) => {
    const owner = nodes[k].site;
    if (!owner || k === owner) return spaceHref(drama, k);
    return spaceHref(drama, k, owner === n.site && requested ? requested : owner);
  };
  const scope=(k:string)=>ids.filter(x=>spacePath(tree,x).includes(k));
  function views(k:string){
    return scope(k).flatMap(x=>{
      const m=nodes[x],s=sites.find(v=>v.id===m.site);
      const inst=m.site===site?.id?state:undefined;
      return (inst?.areas.find(a=>a.id===m.area)||s?.instances.find(i=>i.id===s.id)?.areas.find(a=>a.id===m.area))?.cards||[];
    });
  }
  const keyword=term.trim().toLowerCase();
  const children=keyword?scope(id).filter(k=>k!==id && [k,nodes[k].title,nodes[k].kind,nodes[k].design,
    ...views(k).filter(c=>c.id===nodes[k].area).map(c=>c.title)].join(" ").toLowerCase().includes(keyword)):spaceChildren(tree,id);
  const links=tree.passages.filter(p=>p.start===id||p.end===id);
  const all=sites.flatMap(s=>s.instances);
  const collection=state&&n.collections[state.id];
  return <article className="place-library">
    <nav><Link to={registryHref(drama)}>资产库</Link> / <Link to={home}>场景背景</Link>
      {path.map(k=><span key={k}> / <Link to={href(k)}>{nodes[k].title}</Link>
        {k===site?.id && requested && state && <> / <Link to={spaceHref(drama,k,state.id)}>{state.title}</Link></>}
      </span>)}
    </nav>
    <h1>{n.title}</h1>
    {sitePage && site ? <p>{site.instances.length} 个实例 · 选择剧情状态，查看工程、房间和机位。</p> : id===root?<p>{ids.length} 个空间 · {sites.length} 个建模地点 · {all.length} 个实例 · {all.filter(i=>i.project.ready).length} 份有效工程</p>:
      <p>{n.kind} · {spaceChildren(tree,id).length} 个子空间 · {views(id).length} 张机位卡</p>}
    {sitePage && site && <div className="place-grid">{site.instances.map(i => {
      const list = cards(i), cover = list.find(c => c.cover.ready)?.cover;
      return <section key={i.id}>
        <Link to={spaceHref(drama, site.id, i.id)}>
          {cover && <img src={media(cover)} loading="lazy" alt=""/>}
          <strong>{i.title} · 实例工程 →</strong>
          <small>{i.project.ready ? "Blender 工程可下载" : "工程缺失或已变更"} · {list.length} 张机位卡</small>
        </Link>
        <Progress list={list}/>
      </section>;
    })}</div>}
    {site && !sitePage && <div className="place-chips">剧情状态 {site.instances.map(i=>
      <Link key={i.id} aria-current={i===state&&(projectPage||site.id!==id)?"page":undefined} to={spaceHref(drama,id,i.id)}>{i.title}{site.id===id?" · 实例工程":""}</Link>)}
      {site.id!==id&&state&&<Link to={spaceHref(drama,site.id,state.id)}>查看{site.title}实例工程 →</Link>}
    </div>}
    {projectPage&&state&&<section className="place-instance">
      <header><h2>{state.title}</h2><code>{state.id} · v{state.project.version}</code>
        {state.project.ready?<a href={download(state.id,state.project)} download={state.id+".blend"}>下载实例 Blender 工程</a>:<b>工程缺失或已变更</b>}
        {state.layout.ready?<a href={download(state.id,state.layout)} download={state.id+".json"}>布局文件</a>:<b>布局异常</b>}
      </header>
      {state.project.ready && state.layout.ready && !!state.commands?.length &&
        <CameraCommand key={state.id+":"+q.get("camera")+":"+q.get("pose")} commands={state.commands}/>}
      <details><summary>工程路径与 SHA-256</summary><code>{state.project.path}</code><br/><code>{state.project.sha256}</code></details>
    </section>}
    {!sitePage && <Progress list={id===root?all.flatMap(cards):projectPage&&state?cards(state):views(id)}/>}
    {projectPage && state && !!state.floorMaps?.length &&
      <InnFloorGuide key={state.id+":"+q.get("camera")} state={state} drama={drama}/>}
    {projectPage&&state&&cards(state).some(c=>c.fieldReviewed)&&
      <nav className="place-chips" aria-label="已复核机位">已复核机位
        {cards(state).filter(c=>c.fieldReviewed).map(c=>
          <Link key={c.id} to={angleHref(drama,state.id,c)}>{c.title} →</Link>)}
      </nav>}
    {id===root&&<small>按实例统计，含同一机位的不同剧情状态。进入地点后选择剧情状态查看工程。</small>}
    {!sitePage&&site&&current&&<section className="space-spec">
      <strong>{site.title} · {state?.title}</strong>{collection&&<>　集合 <code>{collection}</code></>}
      <div>{n.placement?"米制坐标 "+n.placement.origin.join(" / "):"米制定位待测"} · {current.inherits?"继承基准，单独登记变化":"基准状态"}</div>
      <div className="space-lod">{Object.entries(current.lod).map(([key,v],idx)=><span key={key}>{key} {["特写","室内","街景","远景"][idx]} · {v?(current.evidence?"已核验":"待核验"):"待建"}</span>)}</div>
      {n.area&&!owned&&<p>沿用基准机位资料。此状态尚无独立机位记录，点击卡片查看基准来源。</p>}
    </section>}
    {!site&&id!==root&&<p>此层用于组织下级空间，尚未登记独立整体工程。</p>}
    {(n.observed||n.design||n.built)&&<section className="space-spec">
      {n.observed&&<p><b>实机观察　</b>{n.observed}</p>}
      {n.built&&<p><b>已建模　</b>{n.built}</p>}
      {n.design&&<p><b>电影美术设计{!n.built&&" · 待制作"}　</b>{n.design}</p>}
    </section>}
    {!sitePage&&links.length>0&&<div className="place-chips">空间连接 {links.map((p,i)=>{
      const other=p.start===id?p.end:p.start;
      return <Link key={i} to={href(other)}>{p.kind} · {nodes[other].title} · {p.evidence?"已测":"待测"}</Link>;
    })}</div>}
    {!sitePage&&local&&base&&state&&<><h2>本处机位</h2><div className="place-grid">{local.cards.map(c=><section key={c.id}>
      <Link to={angleHref(drama,owned?state.id:base.id,c)}>
        {c.cover.ready&&<img src={media(c.cover)} loading="lazy" alt=""/>}<strong>{c.title}</strong>
        <small>{c.invalid?"文件异常":c.accepted?"已验收":c.fieldReviewed?"实机复核通过 · 待签核":c.count===5?"待校准与验收":"待补 "+(5-c.count)+" 张"} · 高清图 {c.count}/5{!c.count?" · 显示母图":""}</small>
      </Link></section>)}</div></>}
    {!sitePage&&spaceChildren(tree,id).length>0&&<>
      <div className="place-tools"><h2>{keyword?"搜索结果":"下级空间"}</h2><input type="search" placeholder="搜索下级空间或编号" aria-label="搜索下级空间" value={term} onChange={e=>filter(e.target.value)}/></div>
      {!children.length&&<p>没有匹配的空间</p>}
      <div className="place-grid">{children.map(k=>{
        const child=nodes[k],group=views(k),pic=group.find(c=>c.count>0)?.cover||group[0]?.cover;
        return <section key={k}><Link to={href(k)}>
          {pic?.ready&&<img src={media(pic)} loading="lazy" alt=""/>}<strong>{child.title}</strong>
          <small>{child.kind} · {group.length} 张机位卡{group.length>1?" · 下属机位示例":""}</small>
        </Link><Progress list={group}/></section>
      })}</div></>}
  </article>;
}
