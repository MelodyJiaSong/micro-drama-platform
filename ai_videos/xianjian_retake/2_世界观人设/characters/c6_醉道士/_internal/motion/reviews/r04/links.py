from pathlib import Path
import re,json,hashlib,os,sys,math
from PIL import Image,ImageDraw,ImageOps
r=Path(__file__).parent.resolve();m=r.parents[1];c=m.parents[1];j=c/'_internal/J43_selected'
S=sorted((c/'skills').glob('k600[234]_*'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def grid(name,arr,n,w,h):
 full=Image.new('RGB',(w*n,(h+24)*math.ceil(len(arr)/n)),(15,15,15));d=ImageDraw.Draw(full)
 for i,(name1,p) in enumerate(arr):
  with Image.open(p) as im:
   im.thumbnail((w,h))
   x=(i%n)*w;y=(i//n)*(h+24);full.paste(im,(x+(w-im.width)//2,y+24+(h-im.height)//2))
   d.text((x+5,y+3),name1,(255,230,100))
 full.save(r/(name+'.jpg'),quality=92)
def collect():
 a=c/'motion/v007/C6Motion_J43_v007.zip'
 target=[a];origin=[j/f for f in ['identity.png','front.png','side.png','back.png','J43.png']]
 grid('j43',[(p.stem,p) for p in origin[:4]],4,360,680)
 target+=origin
 for s in S:
  key=s.name[:5]
  md=s/(s.name+'.md');txt=md.read_text(encoding='utf8')
  links=re.findall(r"\]\(http://127.0.0.1:8766/file/[^)]*/skills/"+s.name+r"/([^)]+)\)",txt.split('## 版本与独立复验')[0])
  art=list(dict.fromkeys([s/z for z in links if z.endswith('.png') and '/unity/' not in z and '/observed/' not in z]))
  observed=list(dict.fromkeys([s/z for z in links if '/observed/' in z]))
  u=s/'ref/unity/v007'
  cam=sorted(u.glob('*.png'));seq=sorted(u.glob('f*.jpg'))
  target.extend([md,*art,*observed,*cam,*seq,u/'color.mp4',u/'white.mp4'])
  print(key,[str(p.relative_to(s)) for p in art],[p.name for p in observed],[p.name for p in cam],len(seq),flush=True)
  for i,p in enumerate(art):
   with Image.open(p) as im:
    im.thumbnail((1700,1400));im.convert('RGB').save(r/f'{key}_art{i}.jpg',quality=95)
  for i,p in enumerate(observed):
   with Image.open(p) as im:
    im.thumbnail((1850,1900));im.convert('RGB').save(r/f'{key}_obs{i}.jpg',quality=95)
  grid(key+'_cam',[(p.stem,p) for p in cam],3,580,352)
  grid(key+'_seq',[(p.stem,p) for p in seq],4,425,240)
  for n in ['color.csv','white.csv','pose.csv','swords.csv','contact.csv','screen.csv']:
   p=m/'takes/v007'/key/n;target.append(p)
   if key=='k6003':print(n, p.open('r').readline().strip())
 for k in ['altar','sleep','forest']:
  target += [m/'replay/baseline'/k/n for n in ['play.mp4','scan.csv','frames.dat']]
 data={p.relative_to(c).as_posix():sha(p) for p in target}
 (r/'inputs.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
 print('input set',sha(r/'inputs.json'))
 for p,h in data.items():
  if ('skills' in p and (p.endswith('.md') or p.endswith('.mp4') or '_peak_v' in p)) or p.endswith('.zip'): print(p,h)
if __name__=='__main__':collect()
