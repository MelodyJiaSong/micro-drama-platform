from code import *
p=ui/'lib/continuity.ts'
s=p.read_text('utf8')
edit(p,('export interface Continuity {','''export type SpatialNode = {
  title:string;kind:string;parent:string|null;site:string|null;area:string|null;
  placement:{origin:number[];size:number[];yaw:number}|null;
  collections:Record<string,string>;
  states:Record<string,{inherits:string|null;lod:Record<string,{id:string}|null>;evidence:unknown}>;
  design?:string;observed?:string;reference?:string;
};
export type SpatialTree={nodes:Record<string,SpatialNode>;passages:{start:string;end:string;kind:string;evidence:unknown}[]};
export const spaceHref=(drama:string,key:string,instance?:string)=>
  reviewHref(drama,"library",{kind:"background",space:key,...(instance?{instance}:{})});
export function spacePath(tree:SpatialTree,key:string){
  const path:string[]=[];
  for(let k:string|null=key;k && tree.nodes[k] && !path.includes(k);k=tree.nodes[k].parent)path.unshift(k);
  return path;
}
export function spaceChildren(tree:SpatialTree,key:string|null){
  return Object.keys(tree.nodes).filter(id=>tree.nodes[id].parent===key);
}
export function spaceTree(drama:string,base:string,tree:SpatialTree,sites:Site[]):TreeNode{
  const visit=(id:string,path:string):TreeNode=>{
    const n=tree.nodes[id],p=path+"/"+id;
    const source=sites.find(s=>s.id===n.site)?.instances.find(i=>i.id===n.site);
    const cards=source?.areas.find(a=>a.id===n.area)?.cards||[];
    const children=spaceChildren(tree,id).map(child=>visit(child,p));
    const leaves=cards.map((c):TreeNode=>({type:"file",path:p+"/camera/"+c.id,
      name:c.title+" · "+c.count+"/5",navigation_href:angleHref(drama,source!.id,c)}));
    return {type:"directory",name:n.title,path:p,navigation_href:spaceHref(drama,id),children:[...children,...leaves]};
  };
  return {type:"directory",name:"场景背景 · "+Object.keys(tree.nodes).length+" 空间",path:base,
    navigation_href:placeHref(drama),children:spaceChildren(tree,null).map(id=>visit(id,base))};
}
export interface Continuity {
  spatial?:SpatialTree;'''),(s[s.index('    if(kind==="background" && book.sites'):s.index('    const rows = groups.map(group')],'''    if(kind==="background" && book.spatial && book.sites)return spaceTree(drama,base,book.spatial,book.sites);
    if(kind==="background" && book.siteError)return {type:"directory",name:"空间登记异常",path:base,navigation_href:placeHref(drama),children:[]};
'''),('      return ["drama", "deck", "kind", "group", "site", "instance", "area"]','''      if(target.has("space"))return target.get("drama")===params.get("drama") && target.get("space")===params.get("space");
      return ["drama", "deck", "kind", "group", "site", "instance", "area","space"]'''),('params.has("id") && !params.has("instance")','params.has("id") && node.path.includes("/camera/")'),('===target.get(k)) &&\n        node.path.split("/").at(-4)===target.get("instance");','===target.get(k));'),('file.endsWith("/asset_registry.json")','file.endsWith("/asset_registry.json") || file.endsWith("/environment_spaces.json")'),('fetch("/api/environment-tree?"+new URLSearchParams({drama:', 'fetch("/api/environment-tree?"+new URLSearchParams({spatial:"true",drama:'),('        book.sites = sites || [];\n        book.siteError = sites===null;', '''        book.sites = sites?.sites || [];
        book.spatial = sites?.tree;
        book.siteError = sites===null || (Array.isArray(sites) && sites.length>0);'''))
p=ui/'components/ProductionCards.tsx'
s=p.read_text('utf8')
edit(p,('import { placeHref,','import { spaceHref,spacePath,placeHref,'),('if(book.sites?.length)return <EnvironmentLibrary','if(book.sites?.length && book.spatial)return <EnvironmentLibrary tree={book.spatial}'),('  const related=env?.shots','''  const node=book.spatial && area && Object.keys(book.spatial.nodes).find(k=>{
    const n=book.spatial!.nodes[k];
    return n.site===place?.id && n.area===area.id;
  });
  const related=env?.shots'''),(next(l for l in s.splitlines() if '{place&&state&&area&&<nav>' in l),'''    {node&&book.spatial&&state&&<nav><Link to={placeHref(drama)}>场景背景</Link>
      {spacePath(book.spatial,node).map(k=><span key={k}> / <Link to={spaceHref(drama,k,book.spatial!.nodes[k].site===place?.id?state.id:undefined)}>{book.spatial!.nodes[k].title}</Link></span>)}
    </nav>}'''))

