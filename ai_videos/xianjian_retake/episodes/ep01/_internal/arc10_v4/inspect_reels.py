from review import *
from mix import S,pcm,level,db
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from urllib.request import urlopen
from urllib.parse import quote
import functools
def proof(path):
 f=root/path
 with Image.open(f)as im:
  im.verify()
 with Image.open(f) as im:
  im.load()
  h,wid=im.height,im.width
  a=np.asarray(im.convert('L'))[::5,::5]
  std=float(a.std())
  return [sha(f),wid,h,round(std,2)]
def verify(n):
 f=board(n)/'audio_preview.json'
 a=read(f);old=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 check=read(w/f'compare{n}.json')
 assert sha(Path(a['audio']))==check['sha']==read(w/f'mix{n}.json')['output']
 assert len(check['lines'])==sum('castId'in q for q in a['cues'])
 assert len(a['cues'])==len(old['cues'])
 cast={x['id']:x for x in read(w/'cast.json')}
 clock=0;pics=[];refs=[];shots={};bads=[]
 for x in a['items']:
  assert abs(x['t']-clock)<.002 and x['end']>x['t']
  clock=x['end']
  assert x['frames'][0]['image']==x['image'] and abs(x['frames'][0]['t']-x['t'])<.002
  for m in x['frames']:
   assert x['t']-.002<=m['t']<x['end']
   pics.append(m['image'])
  for q in x['referencePacks']:
   refs.extend(i['path']for i in q['images'])
  shots[(x['chapter'],x['shot'])]=x
 assert abs(clock-a['duration'])<.001
 for ch in a['chapters']:assert abs(next(x['t'] for x in a['items'] if x['chapter']==ch['id'])-ch['t'])<.002
 track=pcm(a['audio'])
 assert abs(len(track)/S-clock)<.06
 for r in a['cues']:
  if 'castId' not in r:continue
  i=int(r['castId'][1:]);x=shots[(r['chapter'],r['shot'])]
  assert cast[i]['pics'][0] in [z['path']for z in x['referencePacks'][0]['images']]
  loud=db(np.quantile(level(track[round(r['t']*S):round(r['end']*S)]),.95))
  if loud< -41:bads.append([r['text'],loud])
 assert not bads,bads
 for info in a['downloads']:
  with ZipFile(board(n)/info['file'])as z:
   assert z.testzip() is None
   assert len(z.namelist())==len(set(z.namelist()))
   if 'boards' in info['file']:assert len([f for f in z.namelist()if f.startswith('boards/')])==len(pics)
 result=dict(ep=n,manifest=sha(f),sound=check['sha'],scenes=len(a['chapters']),shots=len(a['items']),frames=len(pics),dialogue=len(check['lines']),minmatch=min(q[-1]for q in check['lines']),seconds=clock)
 print(result['ep'],result['dialogue'],result['minmatch'],flush=True)
 return result,pics,refs
if __name__=='__main__':
 eps=list(map(int,sys.argv[1:])) or list(range(1,11))
 if eps==[0]:
  pics=[];refs=[]
  for i in range(1,11):
   for item in read(w/f'layout{i}.json')['items']:
    pics.extend(f['image'] for f in item['frames'])
    refs.extend(z['path'] for q in item['referencePacks']for z in q['images'])
  files=sorted(set(pics+refs))
  with ThreadPoolExecutor(4)as pool:info=dict(zip(files,pool.map(proof,files)))
  small=[(Path(k).stem,v[1:])for k,v in info.items()if k in pics and (v[1]<720 or v[2]<395 or v[3]<10)]
  print('sizes',len(small),small[:10],flush=True)
  print('frames',len(pics),'distinct',len(set(pics)),'refs',len(set(refs)))
  save(w/'all_images.json',info)
 else:
  info=read(w/'all_images.json')
  res=[]
  for i in eps:
   data,pics,refs=verify(i)
   for f in set(pics+refs):assert sha(Path(f))==info[f][0],f
   res.append(data)
  save(w/f'validated{eps[0]}_{eps[-1]}.json',res)
