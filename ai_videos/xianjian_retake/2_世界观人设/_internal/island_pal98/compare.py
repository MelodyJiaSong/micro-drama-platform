from audit import *
from PIL import ImageDraw,ImageOps
reg=json.loads((drama/ar.CATALOG).read_bytes());assets={i['id']:i for i in reg['assets']}
def sheet(name,rows,w=256,h=144):
 im=Image.new('RGB',((w+2)*max(len(r) for r in rows),(h+19)*len(rows)),(24,25,26));d=ImageDraw.Draw(im)
 for i,row in enumerate(rows):
  for j,(label,f) in enumerate(row):
   px,py=(w+2)*j,(h+19)*i
   if Path(f).is_file():
    with Image.open(f) as img:
     pic=ImageOps.contain(img,(w,h));im.paste(pic,(px+(w-pic.width)//2,py))
   d.text((px+3,py+h),label,fill='white')
 im.save(root/(name+'.jpg'),quality=92)
if __name__=='__main__':
 for k in sites:
  rows=[]
  for card in reg['buildings'][k]['cameras']:
   e=reg['environments'][card]
   if k!=e['instance']:e=e['variants'][k]
   rows.append([(card+' '+n,assets[ref['id']]['path'])for n,ref in zip(['master','front','reverse','side','wide','plan'],[e['master'],*e['views'].values()]) if ref])
  sheet('official_'+k,rows,205,116)
 for p in (drama/'episodes/ep01/previews').glob('ep0[346]*/preview.json'):
  a=json.loads(p.read_bytes());items=a.get('items',[]);print(p.parent.name,len(items))
  if len(items)<8:continue
  selected=[(str(i['shot'])+' '+str(round(i['t'],1)),i['image'])for i in items if i.get('image') and i.get('shot') and 't' in i]
  if selected:
   sheet('film_'+p.parent.name,[selected[i:i+6]for i in range(0,len(selected),6)],173,98)