from pathlib import Path
from PIL import Image,ImageDraw
import json,sys
R=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def sheet(name,files,n=3,w=420):
 h=int(w*.584)
 out=Image.new('RGB',(w*n,(h+21)*((len(files)+n-1)//n)),'#222222')
 for i,f in enumerate(files):
  x=i%n*w;y=i//n*(h+21)
  ImageDraw.Draw(out).text((x+4,y+3),f.parent.name+'/'+f.name,fill='white')
  if not f.exists():continue
  im=Image.open(f);im.thumbnail((w,h));out.paste(im,(x,y+20))
 out.save(R/'729'/ (name+'.jpg'),quality=91)
if __name__=='__main__':
 (R/'729').mkdir(exist_ok=True)
 m=R/sys.argv[1]
 for k in sys.argv[2:]:
  s='yuhang_after'if k.endswith('After') else 'yuhang'
  c=k.removesuffix('After')
  p=read(m/'selection.json')if s=='yuhang'else read(m/'variants.json')[s]
  files=[]
  for i,v in enumerate(['front','reverse','side','wide','plan']):
   files.extend([R/p[c][i],m/'inspection'/(('plans_'if i==4 else 'house_')+s)/(c+'_'+v+'.jpg')])
   if c in ('lower','annex'):files.append(m/'diagnostics/guests_warm'/(c+'_'+v+'.jpg'))
  if k=='hallAfter':files.append(R/'photos/hallAfter3/plan.png')
  sheet(k,files,3 if c in ('lower','annex') else 2,350)
