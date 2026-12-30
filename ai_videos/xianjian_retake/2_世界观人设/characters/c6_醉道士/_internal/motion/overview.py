"""仅供本机逐格审看，切勿将诊断接触表当作单张素材。"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
M=Path(__file__).parent.resolve()
def sheet(files,columns,width,out):
    cols=min(len(files),columns)
    if not cols:return
    h=round(width*9/16);gap=4
    im=Image.new('RGB',((width+gap)*cols,((len(files)+cols-1)//cols)*(h+22+gap)),'#16191e')
    draw=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)
    for i,f in enumerate(files):
        x=(i%cols)*(width+gap);y=(i//cols)*(h+22+gap)
        with Image.open(f) as raw:
            raw.thumbnail((width,h),Image.Resampling.LANCZOS);im.paste(raw,(x,y))
        draw.text((x+4,y+h),f.parent.name+' '+f.stem,font=font,fill='white')
    im.save(out,quality=92)
if __name__=='__main__':
    p=M/'takes'/sys.argv[1]
    keys=sys.argv[2:]
    for q in p.iterdir():
        if q.is_dir() and (not keys or q.name in keys):
            sheet(sorted(q.glob('f*.jpg')),4,354,q/'review.jpg')
            sheet([q/(k+'.png') for k in ['Master','Front','Side','Back','ThreeQuarter','Top','Detail','Contact','white'] if (q/(k+'.png')).is_file()],3,416,q/'angles.jpg')
    for k in ['Master','white','Contact']:
        sheet(sorted(p.glob('*/'+k+'.png')),4,362,p/(k+'-all.jpg'))
