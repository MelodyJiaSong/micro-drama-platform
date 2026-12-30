from common import *
import csv
from PIL import Image, ImageDraw
def sheet(paths,dest,w=344,cols=4):
 h=int(w*9/16)
 board=Image.new('RGB',(w*cols,(h+22)*((len(paths)+cols-1)//cols)), '#11141e')
 draw=ImageDraw.Draw(board)
 for i,p in enumerate(paths):
  img=Image.open(p).convert('RGB');img.thumbnail((w-1,h))
  x=i%cols*w;y=i//cols*(h+22)
  board.paste(img,(x,y))
  label=(f"F{1+int(p.stem):03d}   {int(p.stem)/24:.2f} s" if p.stem.isdecimal() else p.stem)
  draw.text((x+4,y+h+2),label,fill='white')
 board.save(dest,quality=94)
def inspect(folder,mode):
 directory=Path('.audit/xj135/frames')/folder
 samples=sorted((directory/mode).glob('*.jpg'))
 if len(samples)>35:samples=samples[::24]+samples[-1:]
 csvp=(directory/(mode+'.csv'))
 print(mode,len(samples))
 if csvp.is_file():
  rows=list(csv.DictReader(csvp.open('r',encoding='utf8-sig'.replace('utf8','utf-8'))))
  for name in ['c6left','c6bottom','c6right','c6top','bladeLeft','bladeBottom','bladeRight','bladeTop','c1X','c1Y','c1IKarm','c1IKleg']:
   r=[(round(float(x[name]),4),int(x['frame'])) for x in rows if x.get(name)]
   if r: print(name,min(r),max(r))
 if samples:sheet(samples,A/(folder+mode+'.jpg'))
if __name__=='__main__':
 for mode in ['color','white']: inspect(sys.argv[1],mode)
