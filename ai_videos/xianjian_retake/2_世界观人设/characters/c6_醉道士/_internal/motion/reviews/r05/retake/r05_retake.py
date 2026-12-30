from pathlib import Path
import sys,json,hashlib,csv,re
dest=Path(__file__).resolve().parent;r=dest.parent;m=r.parents[1];c=m.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records=json.loads((r/'r05metrics.json').read_text(encoding='utf-8'))
out={}
for k in ['k6005','k6006']:
 ss=records[k]['sha'];doc=c/next(iter(ss));d=doc.parent
 his=m/'history/v007'/k/'r05';pk=m/'checks/v007'/k/'pack.json'
 dic=json.loads(pk.read_text(encoding='utf-8-sig'));prior=json.loads((his/'pack.json').read_text(encoding='utf-8-sig'))
 print(k,'diffkeys',[n for n in prior if prior[n]!=dic.get(n)])
 print('page',str(dic['page'])[:180],dic['flags'],dic['state'])
 files=[doc,pk,c/'motion/v007/C6Motion_J43_v007.zip',d/'ref/unity/v007/color.mp4',d/'ref/unity/v007/white.mp4',m/'takes/r05_open7'/k/'pose.csv']
 art=['ref/film/v01/close.png','ref/film/v01/reverse.png',d.name+'_peak_v2.png','ref/film/v04/second.png','ref/film/v06/give.png'] if k=='k6005' else ['ref/film/v06/level.png','ref/film/v06/stride.png','ref/film/v01/close.png',d.name+'_peak_v5.png','ref/film/v05/shift.png']
 files.extend(d/name for name in art)
 t=doc.read_text(encoding='utf-8').split('### 早期试作')[0]
 for f in files[6:]:assert f.name in t,f
 assert '/v01/phases.png' not in t and '_peak_v1.png' not in t
 assert dic['archive']==sha(files[2])
 assert dic['page']==sha(doc)
 for j in [3,4]:
  f=files[j]
  assert dic['movies'][f.name]==sha(f)==ss[f.relative_to(c).as_posix()]==sha(m/'takes/v007'/k/f.name)
  assert dic['sourceAlignment']==sha(files[5])==sha(m/'takes/v007'/k/(f.stem+'.csv'))
 if k=='k6005':print('U136 matches angle',sha(files[8])==sha(d/'ref/film/v02/angle.png'))
 for f in files:print(f.name,sha(f))
 out[k]={f.relative_to(c).as_posix():sha(f) for f in files+list(his.glob('*'))}
 for f in files[6:]:assert sha(f)==dic['film'][f.relative_to(d).as_posix()]
 pose=list(csv.DictReader(files[5].open()))
 for i in ([55,104,136,210,257] if k=='k6005' else [0,51,78,91,129,163,191]):
  p=pose[i];print(i,*[round(float(p[n]),4) for n in ['hipY','rFootX','lFootX','rFootY','lFootY','rPalmX','rPalmY','lPalmY']])
path=dest/'r05_retake_inputs.json'
path.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8');print(path.name,sha(path))

