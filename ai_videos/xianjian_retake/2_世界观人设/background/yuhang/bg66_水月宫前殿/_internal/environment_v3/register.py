from pathlib import Path
import sys,json,hashlib
root=Path.cwd()
sys.path[:0]=[str(root),str(root/'ai_videos/xianjian_retake/episodes/ep01/_internal/input_completion')]
from inventory import read,save,sha,regpath,sh,sel,ep
from tools.asset_registry import Registry,verify_file
from tools.seedance_audit import audit_scene
from PIL import Image
here=Path(__file__).resolve().parent.relative_to(root)
path=here/'master.png'
with Image.open(path) as im:
 print(im.size);im.verify()
files=[regpath,sel,sh/'series.json',sh/'local/ep04_s1.json']
before=list(map(sha,files))
reg,doc,series,sheet=map(read,files)
items=reg['assets']
old=next(a for a in items if a['id']=='bg66_shuiyue_environment_v2')
key='bg66_shuiyue_environment_v3'
master=dict(old,id=key,version='03',title='仙灵岛 · 水月宫前殿',status='candidate',path=path.as_posix(),sha256=sha(path))
old.update(status='retired',variant='environment_v2')
if key not in {a['id'] for a in items}:items.insert(items.index(old),master)
else:assert next(a for a in items if a['id']==key)==master
r=Registry.model_validate(reg)
for a in r.assets:
 if a.subject=='bg66':verify_file(root,a)
sc=doc['scenes']['ep04_s1'];assert sc['sha256']==before[-1]
bgs=sheet['variants'][0]['backgrounds']
bgs[:]=[dict(asset=key,image=master['path'],name='环境母图 03 · 待审，未用于出片',shots=[])]+[b for b in bgs if b.get('asset')!=key]
entry=next(e for e in series['scenes'] if e['part']=='ep04' and e['id']=='s1')
assert entry['revision']==sheet.pop('revision')
entry['revision']=sheet['revision']=hashlib.sha256(json.dumps(sheet,sort_keys=True).encode()).hexdigest()
assert list(map(sha,files))==before
if 'write' in sys.argv:
 save(regpath,reg);save(files[-1],sheet);sc['sha256']=sha(files[-1]);save(files[2],series);save(sel,doc)
 report=audit_scene(root,ep.resolve(),'ep04_s1')
 print(report['validation'])
 assert len(report['shots'])==8 and all(t['status']=='passed' for t in report['validation'])
