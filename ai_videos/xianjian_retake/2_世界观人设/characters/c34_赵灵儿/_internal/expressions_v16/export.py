from make import *
from overview import render
def locate(i):
 key=name(i)
 selected=read(w/'selection.json') if (w/'selection.json').exists()else {}
 f=w/(selected.get(key,key)+'.png')
 assert f.exists(),f
 return f
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def qc(ks):
 paths=[base]+[locate(i) for i in ks]
 for p in paths:
  ff('-i',p,'-vf','scale=630:945,crop=420:410:62:72','-frames:v',1,'-q:v',1,w/(p.stem+'.jpg'))
def build():
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 ev=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'expressions_v16'in v]
 rec=[];used={sha(base)}
 out=w/'pack';out.mkdir(exist_ok=True)
 shutil.copyfile(base,out/base.name)
 for i in range(31,41):
  f=locate(i)
  x=[r for r in ev if Path(r['target'])==f and r['operation']=='image_gen'][-2:]
  assert x[0]['event']=='request' and x[1]['event']=='result' and x[0]['request_id']==x[1]['request_id']
  assert [v['sha256']for v in x[0]['request']['references']]==[sha(base)]
  assert x[1]['response']['returncode']==0
  assert sha(f)not in used;used.add(sha(f))
  with Image.open(f)as im:
   im.verify();print(name(i),im.size)
   assert im.size==(1024,1536)
  rec.append(dict(id=name(i),source=sha(base),image=sha(f),size=list(im.size),provider=x[0]['provider'],request=x[0]['request_id']))
  shutil.copyfile(f,out/(name(i)+'.png'))
 save(w/'check.json',dict(images=rec,selection=False))
 if (w/'labels.json').exists():
  for i,s in enumerate(read(w/'labels.json')):brief[i][0]=s
 render(out)
 ff('-i',out/'overview.jpg','-vf','scale=1200:-2','-q:v',1,w/'grid.jpg')
 (out/'index.html').write_text((w/'page.html').read_text(encoding='utf8').replace('%%LABELS%%',json.dumps([v[0]for v in brief],ensure_ascii=False)),encoding='utf8')
 with zipfile.ZipFile(out/'LY31-40.zip','w')as z:
  for i in range(31,41):z.write(locate(i),name(i)+'.png')
 with zipfile.ZipFile(out/'LY31-40.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for i in range(31,41):assert z.read(name(i)+'.png')==locate(i).read_bytes()
 for place in ([] if 'draft' in sys.argv else [dest,web]):
  place.mkdir(exist_ok=True,parents=True)
  for f in out.iterdir():
   if not (place/f.name).exists() or sha(place/f.name)!=sha(f):shutil.copyfile(f,place/f.name)
   assert sha(f)==sha(place/f.name)
if __name__=='__main__':
 if 'qc' in sys.argv:qc([int(k)for k in sys.argv[2:]])
 else:build()
