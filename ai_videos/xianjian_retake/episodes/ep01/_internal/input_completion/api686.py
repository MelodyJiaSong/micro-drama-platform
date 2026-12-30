from code import *
edit("projects/ai_video_management/apps/api/routes/video_review__route.py",("@router.get('/api/environment-home')",'''@router.get('/api/environment-tree')
def environment_tree(drama: str):
    """One projection for the sidebar, catalog, area links and instance downloads."""
    from tools.asset_registry import registry
    owners = {p.parents[1].name:p.parents[1] for p in
              (review.ROOT / "ai_videos").glob("*/_internal/asset_registry.json")}
    if drama not in owners:
        return []
    try:
        reg = registry(owners[drama])
    except (ValueError, OSError) as exc:
        raise HTTPException(409, "环境资产登记未通过校验") from exc
    table = {item.id:item for item in reg.assets}
    def file(ref):
        item = table[ref.id]
        return dict(path=item.path,sha256=ref.sha256,version=ref.version,ready=_file_state(item)=="ready")
    sites = {}
    for key, instance in reg.buildings.items():
        site = sites.setdefault(instance.site,dict(id=instance.site,title=instance.title,instances=[]))
        project, layout = file(instance.blender), file(instance.layout)
        areas = {}
        for card in instance.cameras:
            home = reg.environments[card]
            state = home.select(key)
            area = areas.setdefault(home.area,dict(id=home.area,title=home.areaTitle,cards=[]))
            views = [file(ref) for ref in state.views.values() if ref]
            valid = [v for v in views if v["ready"]]
            master = file(state.master)
            complete = (state.status=="current" and not state.gaps() and len(valid)==5
                        and project["ready"] and layout["ready"] and master["ready"])
            area["cards"].append(dict(id=card,deck=home.deck,title=state.title,
                cover=next(iter(valid),master),count=len(valid),accepted=complete,
                invalid=len(valid)!=len(views) or not master["ready"]))
        site["instances"].append(dict(id=key,title=instance.state,project=project,
            layout=layout,areas=list(areas.values())))
    return list(sites.values())


@router.get('/api/environment-home')'''))
edit(ui/'lib/continuity.ts',('export interface Continuity {','''export type EnvironmentFile = {path:string;sha256:string;version:string;ready:boolean};
export type EnvironmentCard = {id:string;deck:string;title:string;cover:EnvironmentFile;count:number;accepted:boolean;invalid:boolean};
export type Area = {id:string;title:string;cards:EnvironmentCard[]};
export type Instance = {id:string;title:string;project:EnvironmentFile;layout:EnvironmentFile;areas:Area[]};
export type Site = {id:string;title:string;instances:Instance[]};
export const placeHref=(drama:string,site?:string,instance?:string,area?:string)=>
  reviewHref(drama,"library",{kind:"background",...(site?{site}:{}),...(instance?{instance}:{}),...(area?{area}:{})});
export function angleHref(drama:string,instance:string,c:EnvironmentCard){
  return reviewHref(drama,c.deck,{id:c.id,instance});
}
export interface Continuity {
  sites?:Site[];
  siteError?:boolean;'''),('["drama", "deck", "kind", "group"]','["drama", "deck", "kind", "group", "site", "instance", "area"]'),('    const rows = groups.map(group => {','''    if(kind==="background" && book.sites?.length) {
      const sites=book.sites.map((s):TreeNode=>({
        type:"directory",name:s.title,path:base+"/"+s.id,navigation_href:placeHref(drama,s.id),
        children:s.instances.map((i):TreeNode=>{
          const p=base+"/"+s.id+"/"+i.id;
          return {type:"directory",name:i.title+" · "+i.areas.length+" 区域",path:p,
            navigation_href:placeHref(drama,s.id,i.id),
            children:i.areas.map((a):TreeNode=>({
              type:"directory",name:a.title,path:p+"/"+a.id,navigation_href:placeHref(drama,s.id,i.id,a.id),
              children:a.cards.map((c):TreeNode=>({type:"file",path:p+"/"+a.id+"/"+c.id,
                name:c.title+" · "+c.count+"/5",navigation_href:angleHref(drama,i.id,c)}))
            }))};
        })
      }));
      return {type:"directory",name:title+" · "+sites.length+" 地点",path:base,navigation_href:placeHref(drama),children:sites};
    }
    const rows = groups.map(group => {'''),('const [file, links] = await Promise.all([','const [file, links, sites] = await Promise.all(['),('          fetchFile(base + "continuity.json"),','          fetchFile(base + "continuity.json"),'),('          fetchFile(base + "review_navigation.json").catch(() => null),','''          fetchFile(base + "review_navigation.json").catch(() => null),
          fetch("/api/environment-tree?"+new URLSearchParams({drama:path.split("/").at(-1)!}),{cache:"no-store"})
            .then(r=>r.ok?r.json():null).catch(()=>null),'''),('        book.inputScenes = await index;','''        book.sites = sites || [];
        book.siteError = sites===null;
        book.inputScenes = await index;'''),('file.endsWith("/shot_inputs.json")','file.endsWith("/asset_registry.json") || file.endsWith("/shot_inputs.json")'),('    if (node.path.endsWith("/continuity/board"))','''    if (node.path.includes("/continuity/library/background/") && node.type==="file" && params.has("id") && !params.has("instance")) {
      const target=new URLSearchParams(node.navigation_href.split("?")[1]);
      return ["drama","deck","id"].every(k=>params.get(k)===target.get(k)) &&
        node.path.split("/").at(-4)===target.get("instance");
    }
    if (node.path.endsWith("/continuity/board"))'''))

