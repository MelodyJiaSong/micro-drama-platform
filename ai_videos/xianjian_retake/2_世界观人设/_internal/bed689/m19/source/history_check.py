from pathlib import Path
import sys,json,hashlib,collections,functools
sys.path.insert(0,str(Path.cwd()))
from tools.asset_registry import registry,digest
from tools.scene_assets import sheet_revision
z=Path(__file__).resolve().parent.relative_to(Path.cwd());d=z.parents[2];e=d/'episodes/ep01';s=e/'_internal/scene_shots'
owner=d/'_internal/asset_consistency.json'; initial=digest(owner); reg=d/'_internal/asset_registry.json'; regsha=digest(reg); shotsha=digest(e/'_internal/scene_assets.json')
read=lambda p:json.loads(p.read_bytes())
nav=read(d/'2_世界观人设/_internal/review_navigation.json')
idx=read(s/'index.json');series=read(s/'series.json')
counts=collections.Counter();issues=collections.defaultdict(list);parts=collections.Counter()
@functools.cache
def h(p):return digest(p) if p.is_file() else None
def check(path,sha=None,kind='文件'):
 if not path or not Path(path).is_file():issues[kind+'缺失'].append([sid,path]);return
 if sha and h(Path(path))!=sha:issues[kind+'摘要变化'].append([sid,path])
 counts[kind]+=1
sid='全剧'
for a in registry(d).assets:check(a.path,a.sha256,'资产')
wanted={(r.get('part','ep01'),r['id']) for r in nav['shotScenes']}
found=set()
for r in idx['scenes']+series['scenes']:
 part=r.get('part','ep01');sid=r['id'];base=s/idx['sha'][:12]
 f=read(s/'local'/f'{part}_{sid}.json')
 if (part,sid) in found or f['id']!=sid or f.get('part','ep01')!=part:issues['场号'].append([part,sid])
 found.add((part,sid));parts[part]+=1
 if 'part' in r:
  rev=sheet_revision(f)
  if rev!=r['revision'] or f['revision']!=rev:issues['版本'].append(sid)
 elif f['sha']!=idx['sha']:issues['版本'].append(sid)
 variants=f.get('variants',[f])
 if len(variants[0]['shots'])!=r['count']:issues['镜数'].append(sid)
 counts['主版镜头']+=len(variants[0]['shots'])
 for v in variants:
  counts['版本']+=1
  ids=[a['id'] for a in v['shots']]
  if len(set(ids))!=len(ids):issues['重复镜号'].append([sid,v.get('id')])
  for b in v.get('backgrounds',[]):
   if b.get('image'):check(b['image'],kind='背景')
   if set(b.get('shots',[]))-set(ids):issues['背景镜号'].append(sid)
  for a in v['shots']:
   counts['镜头']+=1
   if set(a.get('used',[])+a.get('other',[]))-set(f['takes']):issues['素材关联'].append([sid,a['id']])
   b=a.get('board')
   if b:
    if b.get('image'):check(b['image'],kind='分镜图')
    if b['media'] not in f['media'] or b['start']>=b['end']:issues['预演映射'].append([sid,a['id']])
   for ref in a.get('references',[]):check(ref['path'],ref.get('sha256'),'镜头参考')
 for m in f.get('media',{}).values():
  if m.get('video'):check(m['video'],m.get('sha'),'场视频')
 for t in f['takes'].values():
  check(t['video'],t.get('videoSha'),'实拍条')
  if t.get('promptPath'):check(t['promptPath'],t.get('promptSha'),'提示词')
  for ref in t.get('refs',[]):
   check(ref.get('snapshot') or ref.get('archive') or ref['path'],ref.get('sha'),'历史原件')
   if ref.get('sha') and h(Path(ref['path']))!=ref['sha']:issues['历史路径已换版或失效'].append([sid,t['id'],ref['path']])
if found!=wanted:issues['导航差异']=sorted(found^wanted)
for r in nav['scenePreviews']:
 sid=r['id'];p=Path(r['path'])/('audio_preview.json' if r.get('audio') or not (Path(r['path'])/'preview.json').exists() else 'preview.json')
 if not p.is_file():issues['预演缺失'].append(str(p));continue
 v=read(p);check(v.get('video') or v.get('audio'),v.get('sha256'),'预演')
out=dict(counts=counts,parts=parts,issues=issues,registrySha256=regsha,selectionSha256=shotsha)
(z/'m16/consistency.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
if '--apply'in sys.argv:
 assert initial==digest(owner) and regsha==digest(reg)and shotsha==digest(e/'_internal/scene_assets.json')
 assert not set(issues)-{'历史路径已换版或失效'}
 from shutil import copyfile
 if not (z/'before_m16/prior_consistency.json').exists():copyfile(owner,z/'before_m16/prior_consistency.json')
 tmp=owner.with_suffix('.audit-tmp');copyfile(z/'m16/consistency.json',tmp);tmp.replace(owner)
print(counts,parts,{k:len(v) for k,v in issues.items()})


