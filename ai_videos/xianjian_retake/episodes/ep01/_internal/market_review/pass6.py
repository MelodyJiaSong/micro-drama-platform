from plan5 import *
from screen import ffcmd
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import zipfile
a=b/'passage';a.mkdir(exist_ok=True)
groups6={3:(17,21),4:(22,27),5:(28,37)}
def main6(k):return 's%d-s%d'%groups6[k]
def sid6(k):return [main6(k)]+['s%d'%n for n in range(groups6[k][0],groups6[k][1]+1)]
def target(k,s):return ep/'previews'/('ep%02d_passage_'%k+s.replace('-','_'))
def dat(k):return a/('ep%02d'%k)
def json6(k,s=None):return dat(k)/((s or main6(k))+'.json')
def source6(s):return ep/'previews'/('x48_review_'+s.replace('-','_'))
def original(k):return page(source6(main6(k)))
def src6(n):return ep/'previews'/('s%d_review_v1'%n)/'_internal'
def panel(rows,prefix,w=237,h=134,cols=5,chunk=30):
 from PIL import ImageDraw,ImageOps
 pics=[]
 for start in range(0,len(rows),chunk):
  job=rows[start:start+chunk];buf=Image.new('RGB',(cols*w,(h+17)*((len(job)+cols-1)//cols)),(19,24,27));dt=ImageDraw.Draw(buf)
  for ii,(label,f)in enumerate(job):
   with Image.open(root/f)as orig:
    tile=ImageOps.contain(orig,(w-1,h));x=(ii%cols)*w;y=(ii//cols)*(h+17)
    buf.paste(tile,(x+(w-tile.width)//2,y+(h-tile.height)//2));dt.text((x+7,y+h+1),label)
  p=prefix.with_name(prefix.name+str(start//chunk)+'.jpg');buf.save(p,quality=91);pics.append(p)
 return pics
def ordered(q):return [(i['chapter']+'.'+i['shot']+('/'+str(j+1)if j else ''),r['image'])for i in q['items']for j,r in enumerate(i['frames'])]
if __name__=='__main__':
 for k in groups6:
  q=original(k);print(k,len(ordered(q)),[x['image']for i in q['items']for x in i['frames']if not(root/x['image']).exists()][:2])
  panel(ordered(q),a/('base%d_'%k),201,113,5,40)
  print([(i['chapter'],i['shot'],round(i['end']-i['t'],1))for i in q['items']if i['end']-i['t']>6])
 print('conflicts')
 review=set(read(reg)['review'])|{finger(root/x[f])for k in groups6 for i in original(k)['items']for x in i['frames']for f in ['original','image']}
 for g in (bs/'background/yuhang',bs/'props'):
  for f in sorted(g.glob('*/*.png')):
   if finger(f)in review and f.name==f.parent.name+'.png':print(f.stem,end=' ')
 print()
 for k,v in names.items():
  if v['id'].startswith('c')and k in {c for s in bk['scenes'][16:37]for i in s['shots']for c in i['cast']}:print(k,Path(v['images'][0]['path']).name,end=' ')
