from code import *
p=ui/'components/EnvironmentLibrary.tsx'
s=p.read_text('utf8').split('export function EnvironmentLibrary')[0].replace('Link,useSearchParams','Link,Navigate,useSearchParams').replace('import {placeHref','import {spaceChildren,spacePath,spaceHref,type SpatialTree,placeHref')
p.write_text(s+'''export function EnvironmentLibrary({drama,sites,tree}:{drama:string;sites:Site[];tree:SpatialTree}){
  const [q]=useSearchParams(),[term,filter]=useState("");
  const {nodes}=tree, home=placeHref(drama);
  const ids=Object.keys(nodes), root=spaceChildren(tree,null)[0];
  const bad=<p role="alert">空间或实例归属不匹配。<Link to={home}>返回场景背景</Link></p>;
  const requested=q.get("instance");
  const oldSite=q.get("site");
  if(q.has("site")||q.has("area")){
    const key=ids.find(k=>nodes[k].site===oldSite && (q.has("area")?nodes[k].area===q.get("area"):k===oldSite));
    return key && !q.has("space") ? <Navigate replace to={spaceHref(drama,key,requested||undefined)}/> : bad;
  }
  const id=q.get("space")??root,n=nodes[id];
  if(!n || !ids.includes(id))return bad;
  const site=sites.find(s=>s.id===n.site);
  const state=site?.instances.find(i=>i.id===(requested??n.site));
  if((q.has("instance")||n.site)&&!state)return bad;
  const base=site?.instances.find(i=>i.id===n.site);
  const projectPage=site?.id===id && !!requested;
  const current=state&&site?nodes[site.id].states[state.id]:undefined;
  const owned=state?.areas.find(a=>a.id===n.area);
  const local=owned||base?.areas.find(a=>a.id===n.area);
  const path=spacePath(tree,id);
  const href=(k:string)=>spaceHref(drama,k,nodes[k].site===n.site?requested||undefined:undefined);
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
    <nav><Link to={home}>场景背景</Link>{path.map(k=><span key={k}> / <Link to={href(k)}>{nodes[k].title}</Link></span>)}</nav>
    <h1>{n.title}</h1>
    {id===root?<p>{ids.length} 个空间 · {sites.length} 个建模地点 · {all.length} 个实例 · {all.filter(i=>i.project.ready).length} 份有效工程</p>:
      <p>{n.kind} · {spaceChildren(tree,id).length} 个子空间 · {views(id).length} 张机位卡</p>}
    {site&&<div className="place-chips">剧情状态 {site.instances.map(i=>
      <Link key={i.id} aria-current={i===state&&(projectPage||site.id!==id)?"page":undefined} to={spaceHref(drama,id,i.id)}>{i.title}{site.id===id?" · 实例工程":""}</Link>)}
      {site.id!==id&&state&&<Link to={spaceHref(drama,site.id,state.id)}>查看{site.title}实例工程 →</Link>}
    </div>}
    {projectPage&&state&&<section className="place-instance">
      <header><h2>{state.title}</h2><code>{state.id} · v{state.project.version}</code>
        {state.project.ready?<a href={media(state.project)} download={state.id+".blend"}>下载实例 Blender 工程</a>:<b>工程缺失或已变更</b>}
        {state.layout.ready?<a href={media(state.layout)} download={state.id+".json"}>布局文件</a>:<b>布局异常</b>}
      </header>
      <details><summary>工程路径与 SHA-256</summary><code>{state.project.path}</code><br/><code>{state.project.sha256}</code></details>
    </section>}
    <Progress list={id===root?all.flatMap(cards):views(id)}/>
    {id===root&&<small>按实例统计，含同一机位的不同剧情状态。进入地点后选择剧情状态查看工程。</small>}
    {site&&current&&<section className="space-spec">
      <strong>{site.title} · {state?.title}</strong>{collection&&<>　集合 <code>{collection}</code></>}
      <div>{n.placement?"米制坐标 "+n.placement.origin.join(" / "):"米制定位待测"} · {current.inherits?"继承基准，单独登记变化":"基准状态"}</div>
      <div className="space-lod">{Object.entries(current.lod).map(([key,v],idx)=><span key={key}>{key} {["特写","室内","街景","远景"][idx]} · {v?(current.evidence?"已核验":"待核验"):"待建"}</span>)}</div>
      {n.area&&!owned&&<p>沿用基准机位资料。此状态尚无独立机位记录，点击卡片查看基准来源。</p>}
    </section>}
    {!site&&id!==root&&<p>此层用于组织下级空间，尚未登记独立整体工程。</p>}
    {(n.observed||n.design)&&<section className="space-spec">
      {n.observed&&<p><b>实机观察　</b>{n.observed}</p>}
      {n.design&&<p><b>电影美术设计 · 待制作　</b>{n.design}</p>}
    </section>}
    {links.length>0&&<div className="place-chips">空间连接 {links.map((p,i)=>{
      const other=p.start===id?p.end:p.start;
      return <Link key={i} to={href(other)}>{p.kind} · {nodes[other].title} · {p.evidence?"已测":"待测"}</Link>;
    })}</div>}
    {local&&base&&state&&<><h2>本处机位</h2><div className="place-grid">{local.cards.map(c=><section key={c.id}>
      <Link to={angleHref(drama,owned?state.id:base.id,c)}>
        {c.cover.ready&&<img src={media(c.cover)} loading="lazy" alt=""/>}<strong>{c.title}</strong>
        <small>{c.invalid?"文件异常":c.accepted?"已验收":c.count===5?"待校准与验收":"待补 "+(5-c.count)+" 张"} · 高清图 {c.count}/5{!c.count?" · 显示母图":""}</small>
      </Link></section>)}</div></>}
    {spaceChildren(tree,id).length>0&&<>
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
''','utf8')
p=ui/'components/EnvironmentLibrary.css'
p.write_text(p.read_text('utf8')+'''
.place-chips a[aria-current=page]{background:#186d62;color:white}
.space-spec{padding:14px 18px;background:#2398870c;border-left:3px solid #368f83;margin:18px 0;line-height:1.8}
.space-lod{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.space-lod span{font-size:13px;padding:3px 9px;border:1px solid var(--border);border-radius:6px}
.place-library>.place-progress,.place-library>.place-grid,.place-library>h2{margin:18px 0}
''','utf8')

