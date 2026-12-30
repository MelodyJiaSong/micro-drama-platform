import os, json, sys, hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
sys.path.append(str(Path('.venv/Lib/site-packages').resolve()))
root=Path(os.environ['TRIAL_BASE']).parents[1]
rev=root/'review'
a,b=rev/'clearwell01',rev/'cutwell01'
jobs=[(a,root/'kits/v2/shuiyue_clearwell.json'),(b,root/'kits/v2/shuiyue_cut_clearwell.json')]
def read(f):return json.loads(Path(f).read_bytes())
def save(f,v):f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def digest(f):
    with Path(f).open('rb') as inp:return hashlib.file_digest(inp,'sha256').hexdigest()
def flatten(v,pre=''):
    if isinstance(v,dict):
        if 'path' in v and 'sha256' in v:yield pre,v
        else:
            for k,i in v.items(): yield from flatten(i,pre+'.'+k if pre else k)
    elif isinstance(v,list):
        for n,i in enumerate(v):yield from flatten(i,pre+'/'+str(n))

jobs=[p for p in jobs if p[0]==Path(os.environ['TRIAL_BASE'])]
from tools import asset_registry as ar
from tools import environment_review as er
from tools import open_environment as oe
import math, collections
owner=root.parents[2]
internal=owner/'_internal'
f_reg=owner/ar.CATALOG
f_space=owner/ar.SPACES
doc=read(f_reg);spatial=read(f_space)
tree=ar.SpatialCatalog.model_validate(spatial)
refs={}
for k in doc['assets']:
    if k['category']=='背景' and not k.get('shot') and k['kind'] in ('geometry','image','plan'):
        refs[k['id']]=k
def links(raw):
    if isinstance(raw,list):
        for i in raw:yield from links(i)
    if isinstance(raw,dict):
        if set(raw)=={'id','version','sha256'}:yield raw['id']
        else:
            for v in raw.values():yield from links(v)
needed=set(links(doc['buildings']))|set(links(doc['environments']))|set(links(spatial))
# Spatial schema is checked only against environment records and their provenance.
todo=list(needed)
while todo:
    key=todo.pop()
    if key not in refs:continue
    for item in refs[key]['sources']:
        if item['id'] not in needed:needed.add(item['id']);todo.append(item['id'])
print('environments',len(needed),'unresolved',len(needed-refs.keys()),sorted(needed-refs.keys())[:3])
subset={k:doc[k] for k in ('drama','schemaVersion','buildings','environments')}
subset.update(packages=[],assets=[it for it in doc['assets'] if it['id'] in needed and it['id'] in refs])
reg=ar.Registry.model_validate(subset)
resolved=tree.validate_assets(reg)
assets={v.id:v for v in reg.assets}
print('bindings',len(resolved),len(assets),flush=True)
def coord(key,p):
    x,y,z=p
    while tree.nodes[key].parent:
        frame=tree.nodes[key].placement
        theta=math.radians(frame.yaw)
        x,y,z=x*math.cos(theta)-y*math.sin(theta)+frame.origin[0],y*math.cos(theta)+x*math.sin(theta)+frame.origin[1],z+frame.origin[2]
        key=tree.nodes[key].parent
    return [round(i,6) for i in (x,y,z)]
for folder,manifest in jobs:
    kit=read(manifest);inst=kit['instance'];space=kit['space']
    g=read(folder/'geometry.json')
    build=reg.buildings[inst];record=tree.nodes[space]
    spatialState=tree.nodes[build.site].states[inst]
    path=Path(kit['project']['path'])
    original=inst=='shuiyue'
    report=dict(instance=inst,space=space,scope='当前剧环境登记及其引用闭包，文件核验限本状态直接交接、分级文件、图源和空间实证。不执行整剧发布。',version=[reg.schemaVersion,tree.schemaVersion],schemaFiles={str(f):digest(f) for f in (Path('tools/asset_registry.py'),Path('tools/environment_review.py'),Path('tools/open_environment.py'))},register={f.name:digest(f) for f in (f_reg,f_space)},validated={'Registry':len(reg.environments),'Building':len(reg.buildings),'SpatialCatalog':len(tree.nodes),'links':len(assets),'spatial.validate_assets':len(resolved)},building=build.model_dump(),hierarchy=[],state=spatialState.model_dump(),gaps=tree.gaps(space,inst),spatialHash=er.spatial_fingerprint(tree,space),origin=coord(space,[0,0,0]),units=tree.units,passages=[],cards={},links={},errors=[])
    k=space
    while k:
        n=tree.nodes[k]
        report['hierarchy'].append(dict(id=k,title=n.title,kind=n.kind,frame=n.placement.model_dump() if n.placement else None,observed=n.observed,design=n.design,built=n.built,reference=n.reference,collection=n.collections.get(inst)))
        k=n.parent
    def pin(ref,role,expected=None):
        asset=assets[ref.id];item=asset.model_dump(exclude_none=True)
        if ref.id in report['links']:return
        report['links'][ref.id]=item
        try:
            assert asset.version==ref.version and asset.sha256==ref.sha256
            assert not asset.shot and asset.kind in ('geometry','image','plan')
            assert asset.category=='背景'
            assert asset.status!='retired'
            if expected is not None:
                assert asset.path==expected['path'] and asset.sha256==expected['sha256']
            ar.verify_file(Path.cwd(),asset)
            item['integrity']='通过'
        except Exception as exc:
            item['integrity']=repr(exc);report['errors'].append([role,ref.id,repr(exc)])
    assert g['scene']==build.scene and g['sha256']==build.blender.sha256 and g['afterSHA']==g['sha256']
    assert record.collections[inst] in g['collections']
    pin(build.blender,'project',kit['project']);pin(build.layout,'layout',kit['layout'])
    for tag,l in spatialState.lod:pin(l,tag)
    pin(spatialState.evidence,'levelProof',kit['levels'])
    for po in tree.passages:
        if space not in (po.start,po.end):continue
        pin(po.evidence,'passage')
        rec=po.model_dump();rec['worldStart']=coord(po.start,po.startPoint);rec['worldEnd']=coord(po.end,po.endPoint)
        report['passages'].append(rec)
    for name,photo in kit['cameras'].items():
        env=reg.environments[name];state=env.select(inst)
        assert resolved[(build.site,env.area)]==space and state.master==state.views['正向']
        assert state.blender==build.blender and state.layout==build.layout
        assert state.instance==inst and state.card==name
        card=dict(state=state.model_dump(),digest=ar.fingerprint(state),release_gaps=state.release_gaps(assets),direct=photo['url'],resolved={})
        report['cards'][name]=card
        for view,ref in state.views.items():
            pin(ref,name+view,photo['views'][view])
            item=assets[ref.id];src=item.photo.stateSource
            if not original:assert src==env.views[view]
        layout=read(kit['layout']['path'])[name]
        assert list(layout['anchors'])==state.anchors and layout['materials']==state.materials
        for angle,values in layout['views'].items():
            r,sc,cname=oe.resolve(Path.cwd(),owner.name,inst,name,angle)
            assert r==path.resolve() and sc==g['scene'] and cname==values['camera']
            got=g['cameras'][cname]
            assert got['eyeError']<0.00005 and got['aimError']<0.001
            assert abs(got['lens']-values['lens'])<.0001 and abs(got['clip'][0]-values['near'])<.0001
            assert values['span'] is None or abs(values['span']-got['span'])<.0001
            card['resolved'][angle]=cname
        print(name,'registered',state.status,state.simulation,card['release_gaps'])
    for key,doc0 in report['links'].items():
        if doc0.get('photo'):
            for s0 in doc0['sources']:
                if s0['id'] in report['links']:assert s0['sha256']==report['links'][s0['id']]['sha256']
    save(folder/'schema.json',report)
    print(folder.name,report['errors'],report['gaps'],list((v['worldStart'],v['worldEnd']) for v in report['passages']),len(report['links']),flush=True)
