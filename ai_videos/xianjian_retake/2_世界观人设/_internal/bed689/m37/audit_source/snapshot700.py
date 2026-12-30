"""余杭客栈交接：只封存本工程实际用到的源文件、校验工具和环境组制作工具。"""
from pathlib import Path
import ast,sys,hashlib,json,shutil
R=Path(__file__).resolve().parent
def digest(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
v=sys.argv[1];p=R/v
assert p.parent==R and p.name.startswith('m')and p.name[1:].isdecimal()
assert all((p/(s+'_689.blend')).is_file()for s in ('yuhang','yuhang_after'))
archive=p/('source'if '--final' in sys.argv else 'audit_source')
archive.mkdir(exist_ok=True)
manifest=archive/'index.json'
names=set("""improve699 illuminate699 cabinet699 assemble roomlib actors692 state695 gallery694 counter694 passage693 body691 transit698 recumbent692 middle696 edge697 kprobe697 hatch693 measure detailcheck clearance anchors689 door695 plan691 insert695 multiview show show_store setup_room westprobe696 rooflight692 through lightbounds693 vision692 portable surfaces691 occupancy691 fit692 guestwalk691 certify spatial691 guest_receipts691 probe697 
acceptInn698 accessClose698 accessView698 allInnUi698 anchor698 ascend698 bridge698 cameraLab698 catalog698 challengeFull698 dependencyLab698 evidence698 fabric698 fitThrough698 floorUi698 furnitureCheck699 handhold698 handOver698 innReviewer698 innUi698 launchLab698 lod698 patchInn698 pickHold698 pilotBlind699 preflight698 proofFirst698 publishInn698 surfaceLab698 tonal698 travel698 yard699 snapshot700""".split())
if len(sys.argv)>2:names.update(a for a in sys.argv[2:] if not a.startswith('--'))
def trace(f):
 assert f.isidentifier() and not f.lower().startswith(('isle','moon','maps696','field696','shui','island','film','shot'))
 fn=R/(f+'.py')
 assert fn.is_file() and fn.resolve().parent==R
 dep=set()
 content=fn.read_text('utf-8-sig')
 compile(content,str(fn),'exec')
 for item in ast.walk(ast.parse(content)):
  if isinstance(item,ast.Import):dep.update(q.name for q in item.names)
  if isinstance(item,ast.ImportFrom)and item.module:dep.add(item.module)
 for d in dep:
  if not d.isidentifier()or not (R/(d+'.py')).is_file()or d in names:continue
  names.add(d);trace(d)
for f in sorted(names):trace(f)
table={f+'.py':digest(R/(f+'.py'))for f in sorted(names)}
out={'projects':{s:digest(p/(s+'_689.blend'))for s in ('yuhang','yuhang_after')},'files':table}
if manifest.exists():assert out==json.loads(manifest.read_bytes())
for n,h in table.items():
 q=archive/n
 if not q.exists():shutil.copyfile(R/n,q)
 assert digest(q)==h
if not manifest.exists():manifest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
print(archive.name,len(table),digest(manifest),flush=True)

