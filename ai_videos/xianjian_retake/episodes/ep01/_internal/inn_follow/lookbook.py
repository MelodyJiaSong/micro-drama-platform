from make3 import *
import urllib.request,urllib.parse
f=drama/'2_世界观人设/_internal/客栈三客对照'
clients=['c3','c4','c5']
doc=read(cc);policy=read(reg)
for parentFile in (reg,cc):
 if not(q/('lookbefore_'+parentFile.name)).exists():shutil.copy2(parentFile,q/('lookbefore_'+parentFile.name))
for g in doc['groups']:
 for c in g['cards']:
  if c.get('id') not in clients:continue
  a=f/(c['id']+'.png')
  for i,z in [(a,'本角色 · 实机与剧照对照'),(f/'trio.png','三人 · 游戏、定妆与剧照')]:
   assert i.exists() and sha(i) not in policy['allowed']
   policy['review'][sha(i)]=rel(i)
   if not any(v['path']==rel(i)for v in c['sources']):c['sources'].append(dict(label=z,path=rel(i)))
for file,body in [(cc,doc),(reg,policy)]:
 tmp=file.with_suffix('.compare.tmp');compact(tmp,body);assert read(tmp)==body;tmp.replace(file)
for k in ['trio']+clients:
 path=f/(k+'.png')
 url='http://127.0.0.1:8766/api/media?path='+urllib.parse.quote(rel(path))
 with urllib.request.urlopen(url,timeout=12)as rsp:
  assert rsp.status==200 and hashlib.sha256(rsp.read()).hexdigest()==sha(path)
  print(rsp.status,rsp.headers['Content-Type'],url if k=='trio'else k)
save(q/'pause.json',dict(at=stamp(),scope='暂停全部涉及苗人角色的视频生成。',archived=[dict(key=i['key'],accepted=i['accepted'],saved=i['saved'])for i in [read(f)for f in(q/'ledger').glob('*.json')]if part(i['key'])in ['s2g2','s2g4','s4g1','s4g3','s4g4','s5g1']],active='仅老道与伙计的第六场补镜。'))
