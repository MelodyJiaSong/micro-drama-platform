import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { publicFileUrl, type Environment, type Point } from "../lib/publicAssets";
import { ancestors, below, childrenOf, shotUrl, spaceUrl, stateChain, type SpaceGraph } from "../lib/publicSpaces";
import { ZoomableImage } from "./ZoomableImage";

type Selection={item:Environment; graph:SpaceGraph; focus:string; state?:string};

const metres=(pt:Point)=>pt.map(x=>x.toFixed(2)).join(" × ");

function Location({graph,focus}:Pick<Selection,"graph"|"focus">) {
  const {nodes}=graph, node=nodes[focus];
  if(!node.parent || node.parent===graph.site)return null;
  const parent=nodes[node.parent];
  const [cx,cy]=parent.placement.origin;
  const [w,h]=parent.placement.size;
  const factor=Math.min(286/w,152/h);
  const X=(x:number)=>160+(x-cx)*factor;
  const Y=(y:number)=>94-(y-cy)*factor;
  const [tx,ty]=node.placement.origin;
  const neighbors=childrenOf(graph,node.parent).filter(k=>k!==focus);
  return <figure className="pa-locator">
    <svg viewBox="0 0 320 188" role="img" aria-label={node.title+"在"+parent.title+"中的集合位置"}>
      <rect width="320" height="188" fill="#f2f6f3"/>
      <rect x={160-w*factor/2} y={94-h*factor/2} width={w*factor} height={h*factor} fill="#fff" stroke="#9daea5" strokeDasharray="4 3"/>
      {[...neighbors,focus].map(k=>{
        const {origin:[x,y],size:[width,depth]}=nodes[k].placement;
        const current=k===focus;
        return <rect key={k} x={X(x-width/2)} y={Y(y+depth/2)} width={width*factor} height={depth*factor}
          fill={current?"#208571":"#a7c0b4"} fillOpacity={current?0.38:0.14}
          stroke={current?"#135c4d":"#a6bbb2"} strokeWidth={current?1.6:.65}><title>{nodes[k].title}</title></rect>;
      })}
      <circle cx={X(tx)} cy={Y(ty)} r="4" fill="#0b5849" stroke="white" strokeWidth="1.3"/>
      <path d="M302 31 L307 15 L312 31 L307 27Z" fill="#255948"/>
      <text x="307" y="44" fontSize="11" textAnchor="middle" fill="#255948">北</text>
    </svg>
    <figcaption>在{parent.title}中的位置　·　俯视包围盒</figcaption>
  </figure>;
}

function ChangeProofs({item,graph,focus,state="normal"}:Selection) {
  const node=graph.nodes[focus], entry=node.states[state];
  const changes=graph.variants[state];
  if(!changes || state==="normal")return null;
  const chain=stateChain(graph,state);
  const source=changes.at;
  const isChild=source!==focus;
  const ids=below(graph,focus);
  const inside=ids.flatMap(id=>graph.nodes[id].cameras);
  const local=changes.proofs.filter(id=>inside.includes(id));
  // The origin shows all witnesses, including the exterior. A child favours its own cameras.
  const angles=!isChild || !local.length?changes.proofs:local;
  return <section className="pa-state-detail" data-state={state}>
    <div className="pa-row"><h2>{entry.title}</h2>
      <span className="pa-fine">Blender 场景　{graph.scenes[state].scene}</span>
    </div>
    <p className="pa-state-path">{chain.map(k=>node.states[k].title).join(" → ")}</p>
    <p>{changes.description}</p>
    {isChild&&<p>继承自 <Link to={spaceUrl(graph,source,state)}>{graph.nodes[source].title}</Link>。{changes.changes[focus]??"本层保留原有构件，变化见所属空间。"}</p>}
    <ul>{Object.entries(changes.changes).filter(([key])=>ids.includes(key) && (key!==focus||!isChild)).map(([key,text])=>
      <li key={key}><Link to={spaceUrl(graph,key,state)}>{graph.nodes[key].title}</Link>　{text}</li>)}</ul>
    <p className="pa-fine">共用基础场地的 {graph.nodes[graph.site].objects.toLocaleString("zh-CN")} 个物件。本次增加 {graph.scenes[state].added} 个物件。所有机位沿用基础工程的坐标和镜头。</p>
    {!local.length&&<p>以下取自{graph.nodes[source].title}的关联机位。</p>}
    {angles.map(v=><div className="pa-state-pair" key={v}>
      <h3>{item.views.find(photo=>photo.key===v)?.title} · 同机位实渲</h3>
      <div className="pa-state-sequence">
        {chain.map(k=>{
          const photo=k==="normal"?item.renders?.find(r=>r.kind==="lighting"&&r.key===v):
            item.stateImages?.find(r=>r.state===k&&r.camera===v);
          if(!photo)return null;
          const src=publicFileUrl(photo.file,photo.sha256);
          return <figure key={k}>
            <ZoomableImage src={src} className="pa-state-image" alt={node.title+" · "+node.states[k].title+" · "+v}/>
            <figcaption><Link to={spaceUrl(graph,focus,k)}>{node.states[k].title}</Link>
              <a download={photo.file} href={src}>下载 ↓</a></figcaption>
          </figure>;
        })}
      </div>
    </div>)}
  </section>;
}

export function SpacePanel({item,graph,focus,state,gallery}:Selection & {gallery?:ReactNode}) {
  const node=graph.nodes[focus];
  const lineage=ancestors(graph,focus);
  const next=childrenOf(graph,focus);
  const whole=focus===graph.site || focus===graph.instance;
  const keys=below(graph,focus);
  const cameras=keys.flatMap(id=>graph.nodes[id].cameras);
  const context=[...lineage].reverse().find(id=>graph.nodes[id].area);
  const area=context?item.layout?.structure?.rooms.find(r=>r.key===graph.nodes[context].area):null;
  const areaById=new Map(Object.entries(graph.nodes).filter(([,n])=>n.area).map(([id,n])=>[n.area,id]));
  const related=whole?[]:graph.passages.filter(p=>
    [p.fromRoom,p.toRoom].some(id=>keys.includes(areaById.get(id)!) || area?.key===id));
  const active=state??"normal";
  const states=Object.keys(node.states);
  const variants=Object.entries(graph.variants).filter(([,v])=>keys.includes(v.at) && v.at!==focus);
  const overlay=!!state && state!=="normal";
  return <section className="pa-space-panel" data-space={focus}>
    <nav className="pa-breadcrumbs" aria-label="空间路径">
      <Link to="/public-assets?section=background">环境资产</Link>
      {lineage.map(id=><Link key={id} to={spaceUrl(graph,id,state)}
        aria-current={focus===id?"page":undefined}>{id===graph.instance?"实例 · "+item.state:graph.nodes[id].title}</Link>)}
    </nav>
    {!whole&&<div className="pa-row"><h1>{node.title}</h1><span className="pa-fine">{node.kind}　·　{node.collections[0]}</span></div>}
    {states.length>1&&<nav className="pa-tabs pa-states" aria-label="切换空间状态">
      {states.map(k=><Link key={k} aria-current={active===k?"page":undefined} to={spaceUrl(graph,focus,k)}>
        {node.states[k].title}</Link>)}
    </nav>}
    {variants.length>0&&<div className="pa-tabs pa-changes"><span className="pa-fine">下级空间变化</span>
      {variants.map(([id,row])=><Link key={id} to={spaceUrl(graph,row.at,id)}>{graph.nodes[row.at].title} · {row.title}</Link>)}
    </div>}
    {overlay&&<ChangeProofs item={item} graph={graph} focus={focus} state={active}/>}
    {next.length>0&&<div className="pa-subtree" aria-label="下级空间">
      {next.map(id=>{
        const child=graph.nodes[id];
        const extent=below(graph,id);
        const local=extent.flatMap(k=>graph.nodes[k].cameras);
        const first=item.views.find(v=>v.key===local[0]);
        const thumb=first?.thumbnail??first;
        const count=Object.keys(child.states).length;
        return <Link className="pa-node" key={id} to={spaceUrl(graph,id,state)}>
          {thumb&&<img loading="lazy" alt="" src={publicFileUrl(thumb.file,thumb.sha256)}/>}
          <span>{id===graph.instance?"进入实例 · "+item.state:child.title}
            <small>{child.kind}{extent.length>1?"　"+(extent.length-1)+" 个子空间":""}
              {local.length?"　"+local.length+" 个机位":""}{count>1?"　"+count+" 种状态":""}</small>
          </span>
        </Link>;
      })}
    </div>}
    {gallery}
    {!whole&&<div className="pa-local-metrics">
      <div>
        {node.note&&<p>{node.note}</p>}
        {area&&<p>{context!==focus?area.name+"　":""}{area.features}</p>}
        <p>集合中心　{node.placement.origin.map(n=>n.toFixed(2)).join("，")} m</p>
        <p>东西 × 南北 × 高　{metres(node.placement.size)} m</p>
        <p className="pa-fine">尺寸按本集合及子集合的几何外缘估算。墙面、共用屋顶及设备可能归上级，净空参照门洞实测。</p>
        <p>集合内共 {node.objects} 个物件，直接归属 {node.ownObjects} 个。</p>
        <details><summary>在 Blender 中查找这个空间</summary>
          <p>{lineage.map(id=>graph.nodes[id].collections[0]).join(" → ")}</p>
          <p>解压整套资产，打开 {item.assembly?.file}，按上述路径选中集合。复用细部时链接本集合，连同外壳复用时链接所属建筑或庭院。需要改动时，在使用项目中建立局部覆盖。</p>
          {active!=="normal"&&<p>先切换至 {graph.scenes[active].scene} 场景查看效果。复用时保留基础集合，并按 {stateChain(graph,active).slice(1).map(id=>node.states[id].title).join(" → ")} 的顺序链接增量。</p>}
        </details>
        <Link to={spaceUrl(graph,graph.instance)}>到实例查看总装和下载工程 →</Link>
      </div>
      <Location graph={graph} focus={focus}/>
    </div>}
    {related.length>0&&<details className="pa-local-doors"><summary>相通空间与入口　{related.length}</summary>
      {related.map(p=><div className="pa-door" key={p.name}>
        {[p.fromRoom,p.toRoom].map(key=>{
          const id=areaById.get(key)!;
          return <Link key={key} to={spaceUrl(graph,id,state)}>{graph.nodes[id].title}</Link>;
        })}
        <span>{p.name}　{p.width} × {p.height} m</span>
      </div>)}
    </details>}
    {!whole&&!overlay&&cameras.length===0&&<p className="pa-fine">
      本层尚无独立机位，可在下方的三维模型中定位。
      {area&&<Link to={shotUrl(item,area.views[0])}>参考{area.name}的关联机位 →</Link>}
    </p>}
  </section>;
}
