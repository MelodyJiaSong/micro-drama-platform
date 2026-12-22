from make import *
import numpy as np
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def choose(j):
 files=sorted(w.glob(f'set{j}_v*.png'))
 if not files:return
 return files[-1]
def photo(i):return w/f'LY{i+1:02}.png'
def split(j):
 f=choose(j)
 if not f:return
 with Image.open(f)as im:im.verify()
 with Image.open(f)as im:
  pixels=np.asarray(im.convert('RGB')).astype('float32')
  b,h=im.size
 def seam(axis,length):
  score=np.abs(np.diff(pixels,axis=axis)).mean(axis=2).mean(axis=1-axis)
  lo=int(length*.47);hi=int(length*.53)
  peak=int(lo+score[lo:hi].argmax()+1)
  return [0,peak if score[peak-1]>10 else length//2,length]
 x=seam(1,b);y=seam(0,h) if j!=2 else [0,h]
 print(f.name,b,h,x,y)
 plan={}
 for t,i in enumerate(groups[j]):
  u,v=t%2,t//2
  x1,x2=x[u:u+2];y1,y2=y[v:v+2]
  wid=x2-x1-10;hei=y2-y1-10
  box=[wid,hei,x1+5,y1+5]
  plan[photo(i).name]=box
  ff('-i',f,'-vf','crop='+':'.join(map(str,box)),'-frames:v',1,photo(i))
 save(f.with_suffix('.json'),dict(source=sha(f),frames=plan))
 ff('-i',f,'-vf','scale=800:-2','-q:v',2,f.with_suffix('.jpg'))
def release():
 files=[photo(i)for i in range(10)]
 hashes={f.name:sha(f) for f in [base]+files}
 assert len(set(hashes.values()))==11
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 events=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'expressions_v13' in v]
 req=[]
 for j in range(3):
  f=choose(j)
  job=f.with_suffix('.job.json')
  if job.exists():
   meta=json.loads(job.read_text(encoding='utf8'))
   assert meta['sha256']==sha(base) and meta['hash']==sha(f) and meta['status']=='stored'
   ev=[x for x in events if Path(x['target'])==f and x['operation']=='image_fetch.create']
   assert ev[-1]['event']=='result' and ev[-1]['request_id']==ev[-2]['request_id'] and [r['sha256'] for r in ev[-2]['request']['references']]==[sha(base)]
   req.append(ev[-1]['request_id']);continue
  ev=[x for x in events if Path(x['target'])==f][-2:]
  assert ev[0]['event']=='request' and ev[-1]['event']=='result' and ev[0]['request_id']==ev[-1]['request_id'] and ev[-1]['response']['returncode']==0,f
  assert [r['sha256'] for r in ev[0]['request']['references']]==[sha(base)]
  req.append(ev[0]['request_id'])
 for f in files:
  with Image.open(f)as im:print(f.name,im.size);assert min(im.size)>480;im.verify()
 ff('-start_number',1,'-i',w/'LY%02d.png','-vf',"scale=420:420:force_original_aspect_ratio=decrease,pad=420:420:(ow-iw)/2:(oh-ih)/2:color=0xf4f3ef,tile=5x2:padding=6:margin=6:color=0xf4f3ef",'-frames:v',1,'-q:v',1,w/'overview.jpg')
 labels=json.dumps([t[0]for t in brief],ensure_ascii=False)
 (w/'index.html').write_text((w/'compare.html').read_text(encoding='utf8').replace('%%labels%%',labels),encoding='utf8')
 with zipfile.ZipFile(w/'LY.zip','w')as z:
  for f in files:z.write(f,f.name)
 with zipfile.ZipFile(w/'LY.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for f in files:assert z.read(f.name)==f.read_bytes()
 for folder in (dest,web):
  folder.mkdir(exist_ok=True,parents=True)
  for f in [base,*files,w/'LY.zip',w/'overview.jpg',w/'index.html']:
   shutil.copyfile(f,folder/f.name)
   assert sha(f)==sha(folder/f.name)
 save(w/'check.json',dict(digests=hashes,requests=req,selected=False))
if __name__=='__main__':
 for j in range(3):split(j)
 if 'go' in sys.argv:release()

