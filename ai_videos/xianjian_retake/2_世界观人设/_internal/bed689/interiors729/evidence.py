from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw
o=Path(__file__).resolve().parent;b=o.parent
def load(q): return json.loads(q.read_bytes())
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def grid(n,seq,w=460,h=265,c=2):
 image=Image.new('RGB',(w*c,(h+19)*((len(seq)+c-1)//c)),'#222222')
 for j,(label,p) in enumerate(seq):
  x=j%c*w;y=j//c*(h+19)
  ImageDraw.Draw(image).text((x+4,y+3),label,fill='white')
  if not p.exists():continue
  with Image.open(p)as im:
   im.thumbnail((w,h));image.paste(im,(x,y+19))
 image.save(o/(n+'.jpg'),quality=94)
def sheets():
 d=load(b/'m38/selection.json'); d.pop('inn')
 for k,v in load(b/'m38/variants.json')['yuhang_after'].items(): d[k+'After']=v
 d['hallAfter'][-1]='photos/hallAfter4/plan.png'
 table=load(b/'m38/v2/acceptance.json')
 checks={}
 dep={}
 for k,files in d.items():
  t=('yuhang_after/' if k.endswith('After') else 'yuhang/')+k.removesuffix('After')
  q=table['tables'][t]
  checks[k]=[dict(path=p,sha=sha(b/p),same=sha(b/p)==fp['sha256'])for p,fp in zip(files,q['photos'])]
  if q['reviews']:
   r=table['reviews'][q['reviews'][0]]
   dep[k]=[sha(Path(r[tag]['path']))==r[tag]['sha256']for tag in ('evidence','receipt')]
  if not (o/(k+'.jpg')).exists():grid(k,[(p,b/p)for p in files],550,316)
  print(k,all(row['same']for row in checks[k]),dep.get(k),flush=True)
 (o/'reference.json').write_text(json.dumps(dict(files=checks,receipts=dep,prior=sha(b/'m38/v2/acceptance.json')),indent=2),'utf8')
if __name__=='__main__':
 for p in (o/'game').glob('*/walk.json'):
  t=load(p)
  grid(p.parent.name+'_game',[(i['frame']+' m'+str(i['map'])+' '+str((i['u'],i['v'])),p.parent/i['frame'])for i in t],320,200,4)
 sheets()
