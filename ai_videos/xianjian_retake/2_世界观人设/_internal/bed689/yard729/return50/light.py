from pathlib import Path
import json,hashlib
from PIL import Image
import numpy as np
W=Path(__file__).resolve().parent
B=W.parents[1]
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixelinfo(im,box):
 n,m=im.size
 x,y,r,b=box
 if r<=1:x,y,r,b=int(n*x),int(m*y),int(n*r),int(m*b)
 a=np.asarray(im)[y:b,x:r,:3]
 gray=np.asarray(im.convert('L'))[y:b,x:r]
 return dict(rect=[x,y,r,b],q10_50_90=np.percentile(gray,[10,50,90]).round(2).tolist(),rgb=np.median(a,axis=(0,1)).tolist(),black16=round(float((gray<16).mean()),5),white245=round(float((gray>245).mean()),5))
M=B/'m50'
rec=load(M/'photo729.json')
by={z['path']:z for z in rec if z.get('room')=='inn'}
R={}
for path in load(M/'selection.json')['inn']:
 p=B/path;r=by[path];im=Image.open(p).convert('RGB')
 assert r['sha256']==sha(p) and r['size']==list(im.size)
 R['photo/'+p.stem]=dict(source=p.as_posix(),sha256=sha(p),size=im.size,pixel=hashlib.sha256(im.tobytes()).hexdigest()==r['pixels'],m46=path in load(B/'m46/selection.json')['inn'])
for ver in ('m50','m46'):
 d=B/ver
 for sub in ('house_yuhang','plans_yuhang','atlas_yuhang','streets_yuhang','court_yuhang'):
  folder=d/'inspection'/sub
  for p in sorted(folder.glob('*.jpg')):
   if (sub in ('house_yuhang','plans_yuhang') and not p.name.startswith('inn_')) or (sub=='atlas_yuhang' and p.name!='yard.jpg'):continue
   receipt=p.with_suffix('.receipt.json') if p.with_suffix('.receipt.json').is_file() else p.with_suffix('.json')
   if not receipt.exists():print('not ready',p);continue
   r=load(receipt)
   im=Image.open(p).convert('RGB')
   item=dict(source=p.as_posix(),sha256=sha(p),size=im.size,receipt=receipt.as_posix(),project=r.get('project'),match_hash=r.get('image')==sha(p),view=r.get('view'))
   if p.name.startswith('inn_'):
    item['view_match']=r.get('view')==load(d/'yuhang_innviews.json').get(p.stem[4:])
   R[f'{ver}/{sub}/{p.stem}']=item
boxes={
 'photo/front':{'楼上向光木板':(1123,306,1269,326),'底层右窗':(1257,443,1400,542),'门里':(984,473,1041,575),'门口铺地':(746,702,938,788),'井旁':(1154,852,1368,909)},
 'm50/house_yuhang/inn_front':{'楼上向光木板':(887,276,953,320),'楼上背光木板':(622,299,666,327),'底层右窗':(835,400,900,461),'门里':(713,401,760,458),'门口铺地':(697,519,846,589),'井旁':(796,666,888,762)},
 'm50/house_yuhang/inn_reverse':{'对门':(651,355,703,435),'门槛近地':(591,662,942,768),'墙下':(905,396,1044,449),'桶与水井':(308,448,450,506)},
 'm50/house_yuhang/inn_wash':{'井下苔':(810,542,886,583),'井上石':(791,410,891,432),'盆水':(549,594,650,615),'铺地':(1076,515,1322,697)},
 'm50/house_yuhang/inn_survey_oldside':{'门里':(458,345,529,453),'门口铺地':(404,496,561,552),'木板':(626,230,683,255)},
 'm50/streets_yuhang/south':{'巷内':(.49,.36,.63,.73),'入口':(.41,.81,.61,.95)}
}
for key,regions in boxes.items():
 for test in {key,key.replace('m50','m46')}:
  if test not in R:continue
  rec=R[test];img=Image.open(rec['source']).convert('RGB')
  rec['measure']={z:pixelinfo(img,v)for z,v in regions.items()}
  print(test, {z:r['q10_50_90'] for z,r in rec['measure'].items()})
for k,r in R.items():
 if not r.get('match_hash',True) or not r.get('view_match',True) or not r.get('pixel',True):print('check',k)
print('count',len(R))
(W/'light.json').write_text(json.dumps(R,indent=1,ensure_ascii=False),'utf-8')
