from pathlib import Path
import sys,json,hashlib,math
from PIL import Image,ImageStat
rv=Path(__file__).resolve().parent.parent
x=rv.parent; d=x.parents[2]
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar
kits={'vow02':'shuiyue_vow','wedding02':'shuiyue_wedding_vow','pill03':'shuiyue_pill'}
get=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
rr=ar.Registry.model_validate_json((d/ar.CATALOG).read_bytes())
sp=ar.SpatialCatalog.model_validate_json((d/ar.SPACES).read_bytes())
sp.validate_assets(rr)
print('SCHEMA',rr.schemaVersion,sp.schemaVersion,len(rr.assets),len(sp.nodes),flush=True)
assets={a.id:a for a in rr.assets}
sv=get(d/'_internal/environment_surveys.json')
def trace_ref(o):
 if isinstance(o,dict):
  if 'path' in o and 'sha256' in o:yield o
  else:
   for v in o.values():yield from trace_ref(v)
for k,key in kits.items():
 ref=x/'kits/v2'/(key+'.json');m=get(ref);inst=m['instance'];space=m['space']
 build=rr.buildings[inst]
 record=dict(registry=rr.schemaVersion,spatial=sp.schemaVersion,kit=sha(ref),space=space,instance=inst,gaps=sp.gaps(space,inst),links=[],errors=[],setDetail=build.model_dump(),node=sp.nodes[space].model_dump(),state=sp.nodes['shuiyue'].states[inst].model_dump())
 conns=[t for t in sp.passages if space in (t.start,t.end)]
 record['passages']=[t.model_dump() for t in conns]
 def check(link):
  a=assets[link.id]
  try:
   if (a.version,a.sha256)!=(link.version,link.sha256):raise ValueError(a.id+' version')
   ar.verify_file(Path.cwd(),a)
   record['links'].append(dict(id=a.id,version=a.version,sha256=a.sha256,path=a.path,sourceCount=len(a.sources),photo=(a.photo.requestId if a.photo else None)))
  except Exception as err:record['errors'].append(str(err)[:350])
 for typ,l in sp.nodes['shuiyue'].states[inst].lod:check(l)
 check(sp.nodes['shuiyue'].states[inst].evidence)
 check(build.layout)
 for t in conns:check(t.evidence)
 record['kitFiles']=[]
 for e in trace_ref(m):
  if e['sha256']!=sha(e['path']):record['errors'].append('hash '+e['path'])
  entry=dict(path=e['path'],sha256=e['sha256'])
  if Path(e['path']).suffix.lower() in {'.jpg','.png'}:
   with Image.open(e['path']) as im:
    lum=im.convert('L');hist=lum.histogram();px=sum(hist)
    entry.update(size=list(im.size),rgb=[round(v,2) for v in ImageStat.Stat(im.convert('RGB')).mean],luma=round(ImageStat.Stat(lum).mean[0],2),black_pct=round(100*sum(hist[:6])/px,4),white_pct=round(100*sum(hist[250:])/px,4))
  record['kitFiles'].append(entry)
 record['views']={}
 for card,row in m['cameras'].items():
  col=rr.environments[card]
  env=col if col.instance==inst else col.variants[inst]
  if env.master!=env.views['正向'] or env.blender!=build.blender or env.layout!=build.layout or env.instance!=inst:record['errors'].append('register '+card)
  record['views'][card]=dict(title=env.title,status=env.status,limitations=env.limitations,materials=env.materials,anchors=env.anchors,sourceNames={})
  for nm,link in env.views.items():
   check(link);record['views'][card]['sourceNames'][nm]=link.model_dump()
   if link.sha256!=row['views'][nm]['sha256'] or assets[link.id].path!=row['views'][nm]['path']:record['errors'].append('view '+card+' '+nm)
  record['views'][card]['survey']=sv.get(inst+'/'+card)
  if inst+'/'+card in sv:
   for doc in sv[inst+'/'+card]['files']:
    if not Path(doc['path']).exists() or sha(doc['path'])!=doc['sha256']:record['errors'].append('old survey '+doc['path'])
 v=get(rv/k/'probe.json');t=get(m['technical']['path'])
 record['actorDiff']={}
 for i,who in enumerate(t['cast']['people']):
  for joint,expected in who['joints'].items():
   nm=joint+'.%03d'%i
   if nm in v['actors'] and v['actors'][nm]['group'].split('.')[-1]==who['area']:
    measured=v['actors'][nm]['origin']
    record['actorDiff'][nm]=dict(tech=expected,actual=measured,delta_mm=round(1000*math.dist(measured,expected),3))
 record['actorDiffGT1']={n:y['delta_mm'] for n,y in record['actorDiff'].items() if y['delta_mm']>1}
 (rv/k/'catalog.json').write_text(json.dumps(record,indent=1,ensure_ascii=False,default=str),'utf8')
 print(k,'files',len(record['kitFiles']),'links',len(record['links']),'errors',record['errors'],'gaps',record['gaps'],'pose',record['actorDiffGT1'],flush=True)
