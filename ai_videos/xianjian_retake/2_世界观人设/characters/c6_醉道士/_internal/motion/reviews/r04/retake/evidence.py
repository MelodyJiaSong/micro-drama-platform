import sys
from pathlib import Path
x=Path(__file__).resolve().parent
sys.path.insert(0,str(x.parent))
from links import *
import difflib,csv,zipfile
def read(p):return p.read_text(encoding='utf-8-sig')
def js(p):return json.loads(read(p))
def put(p,data):p.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def old(p,h):assert p.is_file() and sha(p)==h, str(p)
orig=js(r/'inputs.json')
A=c/'motion/v008/C6Motion_J43_v008.zip'
key8='96595ad3caf0726d014f7cc1ae01f70402787a565ee6c22ef6bd39139e8eb88b'
def lock():
 old(r/'blind.md','ba56f34e2e0d7198ceef49e6d73bd02cdb31c5331b54c748d391e9bf04001fd0')
 old(r/'report.md','2fa3a61bb0566fc6007acc584330ca54be21beaf1bb046aed82ed9d5b8699f4a')
 old(r/'inputs.json','3497fbeabccb4ecc750125383758411baf26acdae715d550c4a517455e71b40f')
 old(A,key8)
 files={};draft={}
 def note(p,hint=None):
  h=sha(p);files[p.relative_to(c).as_posix()]=h
  if hint and h!=hint: print('HASH CHANGED',p.name,h,hint,flush=True)
  return h
 note(A)
 for p in [r/'report.md',r/'blind.md',r/'inputs.json']:note(p)
 for s0,h in orig.items():
  p=c/s0
  if s0.endswith('.md'):
   p=m/'history/v007'/p.parent.name[:5]/'r04'/p.name
  if not p.is_file() or sha(p)!=h:print('old changed',s0,flush=True)
  if 'replay/baseline' in s0 or 'J43_selected' in s0:note(p,h)
 for s in S:
  key=s.name[:5];a=m/'history/v007'/key/'r04';o=a/(s.name+'.md');p=s/o.name;t=m/'takes/v008'/key
  u=s/'ref/unity/v008'
  for f in a.iterdir():
   if f.is_file():note(f)
  metadata=m/'checks/v008'/key/'pack.json';pk=js(metadata)
  note(metadata);note(p,pk['page'])
  print(key,'oldPage',sha(o)==orig[p.relative_to(c).as_posix()],'archive',pk['archive']==key8, 'archiveOld',js(a/'pack.json')['archive']==orig['motion/v007/C6Motion_J43_v007.zip'])
  fields=read(p).split('## 版本与独立复验')[0].split('### 早期试作')[0]
  current=[]
  for f,h in pk['film'].items():
   h2=note(s/f,h)
   if f in fields:
    current.append(f)
    with Image.open(s/f) as im:
     im.thumbnail((1536,1320));im.convert('RGB').save(x/(key+'_'+Path(f).stem+'.jpg'),quality=95)
  print(key,'active',current,flush=True)
  for q,h in pk['proof'].items():
   pp=list((s/'ref/observed').rglob(q));assert len(pp)==1
   note(pp[0],h)
  for f,h in pk['movies'].items():note(u/f,h)
  for f,h in pk['stills'].items():note(u/(f+'.png'),h)
  for f in sorted(u.glob('f*.jpg')):note(f)
  diffs={}
  for f in ['pose.csv','white.csv','color.csv','contact.csv','screen.csv','swords.csv']:
   h=note(t/f)
   oldp=m/'takes/v007'/key/f
   if oldp.exists():
    rows0=read(oldp).splitlines(); rows=read(t/f).splitlines()
    inds=[i-1 for i,(a0,b) in enumerate(zip(rows0,rows)) if a0!=b]
    diffs[f]={'same':h==sha(oldp),'rows':len(rows)-1,'old':len(rows0)-1,'changes':inds}
  print(key,'track',[(k,len(v['changes']),v['changes'][:1],v['changes'][-1:]) for k,v in diffs.items()],flush=True)
  draft[key]={'active':current,'tracks':diffs}
  d=difflib.unified_diff(read(o).splitlines(),read(p).splitlines(),n=0)
  (x/(key+'.diff.txt')).write_text('\n'.join(t for t in d if 'http:' not in t),encoding='utf8')
 put(x/'inputs.json',files);put(x/'changes.json',draft)
 print('audit',len(files),'files',sha(x/'inputs.json'))
if __name__=='__main__':lock()
