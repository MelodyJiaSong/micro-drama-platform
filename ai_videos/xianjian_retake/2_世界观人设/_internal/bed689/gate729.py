"""按本版实测坐标运行正式院落条件。仅存放诊断，绝不写发布回执。"""
from pathlib import Path
from types import SimpleNamespace
import inspect,sys,hashlib,json,math
R=Path(__file__).resolve().parent
repo=Path.cwd().resolve()
sys.path.insert(0,str(repo))
from tools import environment_review as er
def read(p):return json.loads(p.read_bytes())
def sha(p):
 with Path(p).open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run(version):
 d=R/version
 day=read(d/'yuhang_daylight.json');src=d/'yuhang_anchors.json';raw=read(src)
 assert sha(d/'yuhang_689.blend')==raw['project']==day['project']
 assert sha(d/'yuhang_layout.json')==raw['layout']==day['desk']
 items=raw['anchors']['inn']
 keys=['井心','蓝布洗衣盆','蓝灰搭布','红晒布','蓝晒布','对门正中','巷口西墙']
 data={k:dict(object=items[k]['name'],center=items[k]['centre'],origin=items[k]['origin'],lo=items[k]['lo'],hi=items[k]['hi'])for k in keys}
 assert all(all(len(r[k])==3 for k in ('lo','hi','center','origin'))and all(x<=y<=z for x,y,z in zip(r['lo'],r['center'],r['hi'])) for r in data.values())
 script=Path(er.__file__)
 evidence=dict(version=version,project=raw['project'],layout=raw['layout'],anchors=sha(src),instance='yuhang',program=script.relative_to(repo).as_posix(),programSha256=sha(script),rule=er.RULE,case='check_court',yard=data)
 try:er.check_court(SimpleNamespace(instance='yuhang'),{'yard':data})
 except Exception as exc:evidence.update(passed=False,error=type(exc).__name__,reason=str(exc))
 else:evidence.update(passed=True)
 source=script.read_text('utf8').splitlines()
 evidence['checks']=[dict(line=i+1,content=t.strip())for i,t in enumerate(source)if ('"井心": ('in t or 'check_round(owner, study, item, i >='in t or 'if last:'in t or 'last and' in t)]
 report=d/'v2';report.mkdir(exist_ok=True)
 q=report/'release_diagnostic.json'
 if q.exists() and read(q)!=evidence:
  keep=q.with_name(q.stem+'_'+sha(q)[:16]+q.suffix)
  if not keep.exists():keep.write_bytes(q.read_bytes())
  assert sha(q)==sha(keep)
 q.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n','utf8')
 print(version,data['井心']['center'],evidence['passed'],evidence.get('reason'),evidence['checks'][:6])
if __name__=='__main__':run(sys.argv[1])
