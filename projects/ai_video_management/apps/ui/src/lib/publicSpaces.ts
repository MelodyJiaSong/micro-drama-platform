import type { Environment, Point } from "./publicAssets";

export type SpaceNode={
  title:string;
  parent:string|null;
  kind:string;
  site:string;
  area:string|null;
  placement:{origin:Point;size:Point;yaw:number};
  cameras:string[];
  collections:string[];
  ownObjects:number;
  objects:number;
  states:Record<string,{title:string;inherits:string|null;from?:string}>;
  note?:string;
};
export type SpaceGraph={
  schemaVersion:"environment-spaces/v1";
  site:string; instance:string; base:string; assembly:string; layout:string; units:"m"; axes:string;
  nodes:Record<string,SpaceNode>;
  passages:NonNullable<NonNullable<Environment["layout"]>["structure"]>["links"];
  variants:Record<string,{title:string;at:string;description:string;inherits:string;proofs:string[];changes:Record<string,string>}>;
  scenes:Record<string,{scene:string;added:number;local:number;geometry:number;inherited:string[]}>;
};
/** Blender east, north and up become X, -Z and Y in the Y-up GLB. */
export function spacePose(place:SpaceNode["placement"],open:boolean) {
  const [x,y,z]=place.origin;
  // A sphere enclosing the collection fits at 1.82 diagonals at a vertical FOV of 32°.
  const radius=Math.max(1.5,1.9*Math.hypot(...place.size));
  return {
    target:`${x}m ${z}m ${-y}m`,
    orbit:open?`-8deg 14deg ${radius}m`:`-22deg 54deg ${radius}m`,
    maxOrbit:`auto 180deg ${Math.max(850,radius*3)}m`,
  };
}
export function ancestors(data:SpaceGraph,id:string):string[] {
  const keys:string[]=[];
  const found=new Set<string>();
  let at:string|null=id;
  while(at!==null) {
    if (!Object.hasOwn(data.nodes,at) || found.has(at)) throw new Error("空间上级缺失或循环。");
    keys.unshift(at);
    found.add(at);
    at=data.nodes[at].parent;
  }
  return keys;
}
export function childrenOf(data:SpaceGraph,id:string) {
  return Object.keys(data.nodes).filter(k=>data.nodes[k].parent===id);
}
export function below(data:SpaceGraph,id:string):string[] {
  return [id,...childrenOf(data,id).flatMap(k=>below(data,k))];
}
export function stateChain(data:SpaceGraph,key:string) {
  const states:string[]=[];
  while(key!=="normal") {
    if(!Object.hasOwn(data.variants,key) || states.includes(key))throw new Error("状态来源缺失或循环。");
    states.unshift(key);
    key=data.variants[key].inherits;
  }
  return ["normal",...states];
}
/** Return actual registered destinations. A state alone points to the space where the change starts. */
export function matchingSpaces(items:Environment[],query:string) {
  const terms=query.toLowerCase().trim().split(/\s+/);
  if (!terms[0]) return [];
  return items.flatMap(item=>{
    const graph=item.spaces;
    if(!graph)return [];
    return Object.entries(graph.nodes).flatMap(([id,node])=>{
      const names=ancestors(graph,id).filter(k=>k!==graph.instance).map(k=>graph.nodes[k].title);
      const label=names.join(" › ");
      const context=[item.id,item.type,...names,node.kind].join(" ").toLowerCase();
      const local=id!==graph.site && id!==graph.instance &&
        terms.some(word=>(node.title+" "+node.kind).toLowerCase().includes(word));
      const rest=terms.filter(word=>!context.includes(word));
      if(!rest.length) return local?[{label,href:spaceUrl(graph,id)}]:[];
      const changes=Object.entries(node.states).filter(([key,state])=>
        key!=="normal" && (local || state.from===id) && rest.every(word=>state.title.toLowerCase().includes(word)));
      // A more specific state ("改造后起火") should not displace an exact match for "改造后".
      const exact=changes.filter(([,v])=>rest.join("")===v.title.toLowerCase());
      return (exact.length?exact:changes).map(([key,state])=>({
        label:label+" · "+state.title,href:spaceUrl(graph,id,key),
      }));
    });
  });
}

export function cameraOwner(data:SpaceGraph,camera:string) {
  return Object.keys(data.nodes).find(s=>data.nodes[s].cameras.includes(camera));
}
export function spaceUrl(data:SpaceGraph,id:string,state?:string) {
  let base="/public-assets?id="+data.site;
  if(id!==data.site)base+="&instance="+data.instance;
  if(id!==data.site && id!==data.instance)base+="&space="+id;
  if(state && Object.hasOwn(data.nodes[id].states,state) && Object.keys(data.nodes[id].states).length>1)base+="&state="+state;
  return base;
}
export function shotUrl(item:Environment,key:string,kind:"view"|"scout"|"render"="view"){
  const data=item.spaces;
  const owner=data && cameraOwner(data,key.replace(/^lighting\./,""));
  if(data)return spaceUrl(data,owner??data.instance)+"&"+kind+"="+key;
  return "/public-assets?"+(item.stage==="study"?"stage=study&":"")+"id="+item.id+"&"+kind+"="+key;
}
export function verifySpaces(item:Environment,data:SpaceGraph) {
  const demand=(ok:boolean)=>{
    if(!ok)throw new Error(item.id+" 的场地、集合、机位或状态与实例不一致。");
  };
  const spec=item.layout?.structure;
  if(!spec || data.schemaVersion!=="environment-spaces/v1" || data.units!=="m" || !data.nodes ||
    data.site!==item.id || data.instance!==spec.instance || data.base!==item.blender?.sha256 ||
    data.layout!==item.coordinates?.sha256 || data.assembly!==item.assembly?.sha256 ||
    item.assembly.file!==data.instance+".blend" || !/^ENV\d+-[A-Z][A-Z0-9]*$/.test(data.instance)) {
    throw new Error("请刷新公共资产库，核对分层工程与空间登记。");
  }
  const {site,instance,nodes,variants}=data;
  demand(nodes[site]?.parent===null && nodes[instance]?.parent===site && nodes[site].objects===item.blender.objects);
  const ids=Object.keys(nodes);
  const cameraIds:string[]=[], areas:string[]=[], collections:string[]=[];
  for(const key of ids) {
    const n=nodes[key], lineage=ancestors(data,key);
    demand(n.site===site && lineage[0]===site && (key===site || lineage[1]===instance));
    demand(key===site || key===instance || /^[a-z][a-z0-9-]*$/.test(key));
    demand(!!n.title && !!n.kind && n.collections.length===1 && n.placement.origin.length===3 &&
      n.placement.size.length===3 && n.placement.size.every(x=>Number.isFinite(x) && x>0) &&
      n.placement.origin.every(Number.isFinite) && n.objects>0 && n.ownObjects>=0 &&
      childrenOf(data,key).reduce((sum,k)=>sum+nodes[k].objects,n.ownObjects)===n.objects);
    collections.push(...n.collections);
    if(n.area)areas.push(n.area);
    cameraIds.push(...n.cameras);
    demand(n.states.normal?.inherits===null);
    const valid=Object.keys(variants).filter(v=>lineage.includes(variants[v].at));
    demand(Object.keys(n.states).length===1+valid.length && valid.every(v=>n.states[v]?.from===variants[v].at &&
      n.states[v]?.inherits===variants[v].inherits && n.states[v]?.title===variants[v].title));
  }
  const images=item.stateImages??[];
  let proofs=0;
  for(const [id,v] of Object.entries(variants)) {
    demand(id!=="normal" && /^[a-z][a-z0-9-]*$/.test(id) && !!data.scenes[id]?.added);
    demand(stateChain(data,id).slice(1).every(s=>ancestors(data,v.at).includes(variants[s].at)));
    demand(Object.keys(v.changes).length>0 && Object.keys(v.changes).every(k=>ancestors(data,k).includes(v.at)));
    demand(v.proofs.length>0 && new Set(v.proofs).size===v.proofs.length);
    for(const cam of v.proofs) {
      const name=site+"_state_"+id+"_"+cam+".jpg";
      demand(cameraIds.includes(cam) && images.filter(photo=>photo.state===id && photo.camera===cam && photo.file===name &&
        photo.bytes>0 && /^[a-f0-9]{64}$/.test(photo.sha256)).length===1);
      proofs++;
    }
  }
  demand(images.length===proofs && new Set(collections).size===ids.length && data.scenes.normal?.local===0);
  demand(cameraIds.length===item.views.length && new Set(cameraIds).size===cameraIds.length &&
    item.views.every(v=>cameraIds.includes(v.key)));
  demand(areas.length===spec.rooms.length && new Set(areas).size===areas.length &&
    spec.rooms.every(r=>areas.includes(r.key)));
  demand(JSON.stringify(data.passages)===JSON.stringify(spec.links));
  return data;
}
