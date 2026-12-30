from pathlib import Path
import sys,json,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.asset_registry import Registry,SpatialCatalog
from tools.environment_review import Study,File,check_walk
d=Path(__file__).resolve().parent
r=d.parents[4]
x=d.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_bytes())
project=sha(x/'v03/shuiyue.blend')
out={'project':project}
for filename,cls in [('drama-assets',Registry),('environment-review',Study),('environment-spaces',SpatialCatalog)]:
 schema=load(Path('tools/schemas')/(filename+'.schema.json'))
 gen=cls.model_json_schema()
 out[filename]=dict(extra=schema.get('additionalProperties'),sameAsModel=all(gen.get(k)==schema.get(k) for k in ['properties','required','$defs']))
reg=Registry.model_validate_json((r/'_internal/asset_registry.json').read_bytes())
sp=SpatialCatalog.model_validate_json((r/'_internal/environment_spaces.json').read_bytes())
e=reg.environments['stonegate']
out['live']=dict(project=e.blender.sha256,viewFiles={k:v.sha256 for k,v in e.views.items() if v},layout=e.layout.sha256,inspection=bool(e.inspection),hasPlacement=bool(sp.nodes['shuiyue.stonegate'].placement))
out['cameras']={k:True for k in load(x/'v03/shuiyue_scout.json')['cameras']if k.startswith('stonegate')}
out['v03']=dict(technicalFiles={file:load(x/'v03'/file)['project']==project for file in ['shuiyue_walk.json','shuiyue_actors.json','shuiyue_scout.json']},registeredProject=any(v.sha256==project for v in reg.assets))
out['routes']={}
for i in [1,2]:
 p=d/f'route{i}'/'walk.json'
 seq=check_walk(r,File(path=p.relative_to(Path.cwd()).as_posix(),sha256=sha(p)))
 out['routes'][f'route{i}']={'commands':list(seq),'walk':sha(p),'frames':len(load(p))}
photos=x/'photos/hd01/stonegate'
out['photos']={}
for p in sorted(photos.glob('*.png')):
 with Image.open(p) as image: size=image.size;image.verify()
 raw=sha(p)
 out['photos'][p.name]=dict(dimensions=size,hash=raw,registered=any(a.sha256==raw for a in reg.assets if a.subject=='stonegate'),sameAsLive=raw in out['live']['viewFiles'].values())
out['imageCount']=len({v['hash']for v in out['photos'].values()})
(d/'schema_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print(out)
