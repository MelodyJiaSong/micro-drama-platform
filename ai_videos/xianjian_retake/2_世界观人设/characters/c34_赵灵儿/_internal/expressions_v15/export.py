from make import *
import collections
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def locate(i):
 key=name(i)
 f=next((p for p in [w/(key+'.png'),w/(key+'_gpt.png')] if p.exists()),None)
 if (w/'selection.json').exists() and key in json.loads((w/'selection.json').read_text(encoding='utf8')):f=w/(key+'_r2.png')
 assert f,key
 return f
def build():
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 ev=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'expressions_v15'in v]
 rec=[];used={sha(base(j)) for j in range(21,31)}
 out=w/'pack';out.mkdir(exist_ok=True)
 shutil.copyfile(refs/'source.png',out/'source.png')
 for i in range(21,31):
  shutil.copyfile(base(i),out/base(i).name)
  f=locate(i)
  x=[r for r in ev if Path(r['target'])==f and r['operation']in ('image_gen','image_fetch.create')][-2:]
  assert x[0]['event']=='request' and x[1]['event']=='result' and x[0]['request_id']==x[1]['request_id']
  ref=w/'LY30.png' if f.stem=='LY30_r2' else base(i)
  assert [v['sha256']for v in x[0]['request']['references']]==[sha(ref)]
  if x[0]['operation']=='image_gen':assert x[1]['response']['returncode']==0
  else:
   data=json.loads(f.with_suffix('.job.json').read_text(encoding='utf8'))
   assert data['hash']==sha(f) and data['status']=='stored'and data['gid']==x[1]['response']
  assert sha(f)not in used;used.add(sha(f))
  with Image.open(f)as im:
   im.verify();print(name(i),im.size)
   assert .64<im.width/im.height<.7 and im.width>700
  rec.append(dict(id=name(i),source=sha(ref),image=sha(f),size=list(im.size),provider=x[0]['provider'],request=x[0]['request_id']))
  shutil.copyfile(f,out/(name(i)+'.png'))
 print(collections.Counter(x['provider']for x in rec))
 revised=locate(30).stem=='LY30_r2'
 if revised:
  before=read(w/'check_v1.json')['images']
  assert before[:9]==rec[:9] and rec[-1]['source']==before[-1]['image']!=rec[-1]['image']
  assert rec[-1]['size']==[1024,1536]
  brief[9]=('原角度 · 甜笑','')
  shutil.copyfile(w/'LY30.png',out/'smile-before.png')
 save(w/'check.json',dict(images=rec,selection=False))
 from overview import render
 render(out)
 ff('-i',out/'overview.jpg','-vf','scale=1120:-2','-q:v',1,w/'grid.jpg')
 from page import page
 html=page()
 if revised:
  html=html.replace('原角度 · 开怀','原角度 · 甜笑').replace('<a href="source.png"', '<a href="smile.html">笑容修改前后</a><a href="source.png"')
  shutil.copyfile(w/'smile.html',out/'smile.html')
 (out/'index.html').write_text(html,encoding='utf8')
 with zipfile.ZipFile(out/'LY21-30.zip','w')as z:
  for i in range(21,31):z.write(locate(i),name(i)+'.png')
 with zipfile.ZipFile(out/'LY21-30.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for i in range(21,31):assert z.read(name(i)+'.png')==locate(i).read_bytes()
 for place in ([] if 'draft' in sys.argv else [dest,web]):
  place.mkdir(exist_ok=True,parents=True)
  for f in out.iterdir():
   if (place/f.name).exists() and sha(f)==sha(place/f.name):continue
   shutil.copyfile(f,place/f.name);assert sha(f)==sha(place/f.name)
if __name__=='__main__':build()

