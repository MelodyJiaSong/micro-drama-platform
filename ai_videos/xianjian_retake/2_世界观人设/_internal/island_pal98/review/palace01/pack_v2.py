from pathlib import Path
import sys,json,hashlib,ast,math
base=Path(sys.argv[1])
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def refs(d):
 if isinstance(d,dict):
  if 'path'in d and 'sha256'in d:yield d
  for v in d.values():yield from refs(v)
 elif isinstance(d,list):
  for v in d:yield from refs(v)
for inst,w in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
 d=base/'review'/w
 assert not (d/'receipt.json').exists()
 kit=base/'kits/v2'/(inst+'_palace.json')
 obj=json.loads(kit.read_bytes())
 old=json.loads((base/'kits'/kit.name).read_bytes());old.pop('footage',None)
 assert obj==old
 j=json.loads((d/'journal.json').read_bytes())
 assert j['baseline']==sha(d/'baseline.md') and j['checkpoint']==obj['checkpoint']
 files=[]
 for r in refs(obj):
  f=Path(r['path'])
  assert sha(f)==r['sha256'],r
  files.append(r['path'])
 assert len(files)==len(set(files))
 (d/'seen.json').write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n','utf8')
 obs=[]
 for line in (d/'objects.tsv').read_text('utf8').splitlines():
  name,t,group,lo,hi,hr,hv,ma=line.split('\t')
  if t in ('MESH','CURVE') and hr==hv=='False':obs.append((name,ast.literal_eval(lo),ast.literal_eval(hi)))
 notes=['供器静态接近试算。取 objects.tsv 的世界包围盒，站位圆半径 0.218 m，高度 0.06 至 1.80 m。只检视记录内的可见网格与曲线，不模拟抓取。']
 for target,x,y,qx,qy,h in [('木匣靠南缘',-9.078,20.14,-9.078,20.5275,1.12),('案上第三支烛',-7.83,15.112,-8.4084,15.112,1.1),('炉东口沿',-3.40,15.1984,-3.814,15.1984,.60)]:
  def dist(x,y,lo,hi):
   return math.hypot(max(lo[0]-x,x-hi[0],0),max(lo[1]-y,y-hi[1],0))
  solids=sorted((round(dist(x,y,lo,hi),4),name)for name,lo,hi in obs if lo[2]<1.8 and hi[2]>.06)
  supports=sorted((round(hi[2],4),name)for name,lo,hi in obs if -.03<=hi[2]<=.06 and dist(x,y,lo,hi)==0)
  notes.append(f'{target} 站点 ({x}, {y}) 目标 ({qx}, {qy}, {h}) 水平距 {math.hypot(qx-x,qy-y):.4f} m 最近三组 {solids[:3]} 支撑面 {supports[-2:]}')
 (d/'reach.txt').write_text('\n'.join(notes)+'\n','utf8')
 print(w,len(files),sha(kit),*notes,sep='\n')
 prep=['独立审查现场记录。以下路径除有前缀外，均相对本审查目录。',str(kit)+' '+sha(kit),str(obj['project']),str(obj['layout']),str(j['thread']),f'本批实核输入 {len(files)} 件。v2 清单逐项与已查阅旧清单移除 footage 后相等。']
 for f in sorted([f for f in d.glob('*/*') if f.suffix in ('.png','.json')] + [d/f for f in ('baseline.md','observations.md','ticket.json','journal.json','objects.tsv','measurement.txt','standins_world.txt','contacts.txt','reach.txt','registry.txt','ui_retry.txt','navigation.txt','seen.json')]):
  prep.append(sha(f)+' '+f.relative_to(d).as_posix())
 for f in ['probe.py','world_probe.py','contacts_probe.py','verify.py','ui_retry.py','navigation_probe.py','pack_v2.py']:
  p=base/'review/palace01'/f
  prep.append(sha(p)+' ../palace01/'+f)
 for f in ('measurement.txt','contacts.txt','reach.txt','registry.txt','ui_retry.txt','navigation.txt'):
  prep+=['\n'+f+'\n',(d/f).read_text('utf8')]
 prep+=['\nstandins_world.txt 节选\n']+[line for line in (d/'standins_world.txt').read_text('utf8').splitlines()if line.startswith(('材质','炉体穿插','关键'))]
 (d/'evidence.txt').write_text('\n'.join(prep)+'\n','utf8')
