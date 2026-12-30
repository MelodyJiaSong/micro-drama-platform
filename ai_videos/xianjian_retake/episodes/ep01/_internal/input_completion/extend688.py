from code import *
from base import *
p=d/'_internal/environment_spaces.json'
s=read(p)
for k,v in s['nodes'].items():
 c=v.pop('collection',None)
 if c:v['collections']={'yuhang':c,'yuhang_after':c+'.001'}
save(p,s)
edit('tools/asset_registry.py',('    collection: Label | None = None','    collections: dict[ID,Label] = Field(default_factory=dict)'),('            if n.area:\n                pair=', '''            if n.collections and set(n.collections)!={k for k,b in reg.buildings.items() if b.site==n.site}:
                raise ValueError(f"{key} 集合与实例不一致")
            if n.area:
                pair='''),('    def validate_assets(self, reg):','''    def gaps(self,key,instance):
        node=self.nodes[key]
        state=self.nodes[node.site].states[instance]
        missing=[]
        if not node.placement:
            missing.append("空间定位待测")
        if not state.evidence:
            missing.append("LOD 未核验")
        if node.kind=="房间" and not any(p.evidence and p.kind!="窗" and key in (p.start,p.end) for p in self.passages):
            missing.append("房间通路待核验")
        return missing

    def validate_assets(self, reg):'''))
edit('tools/scene_assets.py',('def environment_report(root, episode, reg, scene, checked=None):','''def shot_space(reg,scene,shot):
    use=shot.environment
    _,binding=scene.unit(shot.id)
    home=reg.environments.get(use.home) if use else None
    state=home.select(binding.instance) if home and binding else None
    building=reg.buildings.get(binding.instance) if binding else None
    if (not state or not building or state.master!=use.master or state.blender!=binding.blender
            or building.blender!=binding.blender or use.home not in building.cameras):
        raise ValueError(f"{shot.id} 镜头缺少有效的空间、实例或机位绑定")
    key=reg._space_ids.get((building.site,home.area))
    if not key:
        raise ValueError(f"{shot.id} 机位没有对应空间")
    return key


def environment_report(root, episode, reg, scene, checked=None):'''),('        failures=production_issues(root,scene,shot,selected,assets,resolve)','''        failures=production_issues(root,scene,shot,selected,assets,resolve)
        space=None
        if getattr(reg,"_spatial",None):
            try:
                space=shot_space(reg,scene,shot)
                issues.extend(reg._spatial.gaps(space,binding.instance))
            except ValueError as ex:
                issues.append(str(ex))'''),('dict(deck=env.deck,card=env.card,title=env.title,','dict(deck=env.deck,card=env.card,title=env.title,space=space,'))
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('def environment_tree(drama: str):','def environment_tree(drama: str, spatial: bool=False):'),('    return project_sites(reg)','''    sites=project_sites(reg)
    if spatial and reg._spatial:
        return dict(sites=sites,tree=reg._spatial.model_dump(exclude_none=False))
    return sites'''))

