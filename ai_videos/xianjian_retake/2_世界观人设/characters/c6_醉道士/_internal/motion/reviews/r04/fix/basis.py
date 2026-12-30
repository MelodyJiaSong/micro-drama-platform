from pathlib import Path
import hashlib,os,sys,zipfile,difflib,json,csv,tempfile
x=Path(__file__).resolve().parent
r=x.parent;t=r/'retake'
m=r.parents[1];c=m.parents[1]
def read(p):return p.read_text(encoding='utf-8-sig')
def rows(p,sep=','):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(a).hexdigest()
def js(p):return json.loads(read(p))
def put(p,z):p.write_text(json.dumps(z,indent=2,ensure_ascii=False),encoding='utf8')
s=next((c/'skills').glob('k6002_*'));u=s/'ref/unity/v008'; page=s/(s.name+'.md')
h=m/'history/v008/k6002/r04_retake'
f=m/'checks/observed';a=s/'ref/observed/v04/G06_altar.png'
o=js(t/'inputs.json')
v8=c/'motion/v008/C6Motion_J43_v008.zip'
v9=c/'motion/v009/C6Motion_J43_v009.zip'
def rel(p):return p.relative_to(c).as_posix()
def check():
 bundle={}
 def write(p,expected=None):
  value=sha(p);bundle[rel(p)]=value
  if expected:assert value==expected,(str(p),value,expected)
 write(t/'report.md','b45b65351e5520d2f95c3e79079bb50e6b236e4d9c49560a4fa74ddf01b9123a')
 write(t/'inputs.json','36eb806aa8ea0131fa1e5addf8cca77a2e00ffae47caef33357497edde1b67c9')
 write(t/'edited.json','cd72e90c6d11311e042e3f91a9cfde43df51a93d3f7b70a9d0ba1eb6dd5d21e9')
 for p in [r/'blind.md',r/'report.md',r/'inputs.json',v8]:write(p,o[rel(p)])
 write(v9,'752d8de7ffd35da80018b0c08e1fd7bcb9dfe38299510efb5ca6965273152159')
 with zipfile.ZipFile(v8) as before,zipfile.ZipFile(v9) as after:
  def inventory(z):return {p:digest(z.read(p)) for p in z.namelist() if not p.endswith('/')}
  old=inventory(before);new=inventory(after)
  print('zip',len(old),len(new),'missing',set(old)-set(new),'added',set(new)-set(old))
  changed=[p for p in sorted(set(old)&set(new)) if old[p]!=new[p]]
  print('changed',changed)
  put(x/'packages.json',dict(old=old,new=new,changed=changed))
  for q in changed:
   if q.endswith('.cs') or q.endswith('.md'):
    diff='\n'.join(difflib.unified_diff(before.read(q).decode('utf-8-sig').splitlines(),after.read(q).decode('utf-8-sig').splitlines(),n=2))
    (x/(Path(q).name+'.diff.txt')).write_text(diff,encoding='utf8')
    print(diff[:3000])
  scope=lambda p:p.endswith('Assets/Editor/Export.cs') or p.endswith('.md')
  assert not any(not scope(p) for p in changed)
 write(h/page.name,o[rel(page)]);write(page)
 write(h/'pack.json',o[rel(m/'checks/v008/k6002/pack.json')])
 write(h/'source.json')
 write(f/'v04.json');write(f/'v04match_altar.json')
 item=js(f/'v04.json')['G06_altar.png']
 write(a,item['sha'])
 for n,v in o.items():
  if n.startswith('skills/k6002_') and (n.endswith('.mp4') or '/unity/v008/' in n or '/film/' in n or '_peak_v' in n or '/observed/' in n and not n.endswith('G06_altar.png')):
   write(c/n,v)
  if n.startswith('_internal/motion/takes/v008/k6002/'):write(c/n,v)
  if n.startswith('_internal/motion/replay/baseline/altar/'):write(c/n,v)
  if n.startswith('skills/k6003_') or n.startswith('skills/k6004_'):
   if n.endswith('.mp4') or '_peak_v' in n or '/film/' in n:write(c/n,v)
 d='\n'.join(v for v in difflib.unified_diff(read(h/page.name).splitlines(),read(page).splitlines(),n=0) if 'http' not in v)
 print('newPage',d[:1640])
 (x/'page.diff.txt').write_text(d,encoding='utf8')
 print('observed',item)
 files=js(f/'v04match_altar.json')['files']
 for code,expected in files.items():
  p=m/'replay'/code/'altar'
  for label,name in [('raw','frames.dat'),('measurements','scan.csv'),('receipt','receipt.json')]:write(p/name,expected[label])
 put(x/'inputs.json',bundle)
 print('evidence',len(bundle),sha(x/'inputs.json'))
if __name__=='__main__':check()
