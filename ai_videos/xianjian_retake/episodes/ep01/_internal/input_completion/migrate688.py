from base import *
from tools.asset_registry import Registry,SpatialCatalog,SPACES
r=Registry.model_validate(reg)
nodes={}
def add(k,t,p,kind,site=None,area=None,collection=None):
 assert k not in nodes
 node=dict(title=t,parent=p,kind=kind,site=site,area=area,placement=None,states={})
 if collection:node['collection']=collection
 nodes[k]=node
add('world','仙剑世界',None,'世界')
groups=[
 ('town','余杭镇','城镇','yuhang port crossing well lane dry fruit smith salt pharmacy ding shore'),
 ('isles','仙灵岛','地域','island maze mercy lotus shuiyue tomb'),
 ('slope','十里坡','地域','hill temple'),
 ('su','苏州','城镇','suzhou sustreet suinn lin'),
 ('village','白河村','城镇','baihe han rice_store'),
 ('dark','黑水镇与荒郊','地域','black cemetery general'),
 ('capital','京城','城镇','opera garden'),
 ('shu','蜀山','地域','mount tower'),
 ('yang','扬州','城镇','yangzhou')]
parents={}
for id,title,kind,keys in groups:
 add(id,title,'world',kind)
 for k in keys.split():parents[k]=id
add('market','街巷与集市','town','街区')
for k in 'crossing well lane dry fruit smith salt pharmacy'.split():parents[k]='market'
for k,b in r.buildings.items():
 if k!=b.site:continue
 kind='建筑' if k in 'yuhang suinn mount temple pharmacy rice_store fruit salt smith well lane dry shore'.split() else '庭院' if k in 'ding lin shuiyue han jade garden'.split() else '洞穴' if k=='cavern' else '街道' if k in ('sustreet','opera','black') else '场地'
 add(k,b.title,parents.get(k,'world'),kind,k)
 for key,v in r.buildings.items():
  if v.site==k:nodes[k]['states'][key]=dict(project=v.blender.model_dump(),inherits=None if key==k else k,lod=dict.fromkeys(['LOD0','LOD1','LOD2','LOD3']),evidence=None)
for k,t,p,kind in [('main','主楼','yuhang','建筑'),('f1','一楼','main','楼层'),('f2','二楼','main','楼层'),('stalls','沿街摊位','port','街区'),('bank','河岸与码头','port','室外'),('inner','内殿','shuiyue','建筑')]:
 add(k,t,p,kind,nodes[p]['site'])
lookup={}
for e in r.environments.values():
 site=r.buildings[e.instance].site
 if (site,e.area) in lookup:continue
 if e.areaTitle==nodes[site]['title']:
  nodes[site]['area']=e.area
  lookup[site,e.area]=site
  continue
 a=e.area
 parent=site;kind='场地';collection=None
 if site=='yuhang':
  if a!='inn':parent='f1' if a in ['lower','annex','hall','kitchen'] else 'f2'
  kind='室外' if a=='inn' else '通道' if a=='loft' else '房间'
  if a in ['bed','sickbed','west','middle','lower','annex','kitchen']:collection='房间 · '+a
 if site=='port':
  if a!='town':parent='stalls' if a in ['veg','fish','sauce','meat','bun'] else 'bank'
  kind='室外'
 if site=='shuiyue':
  if a not in ['stonegate','hallway']:parent='inner'
  kind='通道' if a in ['stonegate','hallway'] else '房间'
 if a in ['guest','shrine','map173','rice']:kind='房间'
 key=site+'.'+a
 add(key,e.areaTitle,parent,kind,site,a,collection)
 lookup[site,a]=key
doc=dict(schemaVersion='environment-spaces/v1',drama=d.name,units='m',nodes=nodes,passages=[])
tree=SpatialCatalog.model_validate(doc)
assert tree.validate_assets(r)==lookup
assert not (d/SPACES).exists()
save(d/SPACES,doc)
print(len(nodes),len(lookup),len(tree.nodes['yuhang'].states))
