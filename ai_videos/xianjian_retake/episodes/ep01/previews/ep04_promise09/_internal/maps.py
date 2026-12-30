from base import *
from PIL import Image,ImageDraw,ImageFont
stages=json.loads((w/'stage.json').read_text('utf8'))
people={'1':'李逍遥','34':'赵灵儿','35':'姥姥','2':'李大娘','3':'苗人头领','4':'蓝巾随从','5':'青衣随从','29':'张四'}
def plate(n):
 p=next((art/'background/yuhang').glob(f'bg{n}_*'));return p/(p.name+'.png')
def person(n):return next((art/'characters').glob(f'c{n}_*/views/*_views.png'))
def mapping(n):return w/f'blocking{n:02}.png'
if __name__=='__main__':
 sheet=Image.new('L',(1200,13*150),255)
 for k,s in stages.items():
  n=int(k)
  im=Image.new('L',(1200,800),255);d=ImageDraw.Draw(im)
  def xy(x,y):return (600+x*86,400-y*86)
  def label(pt,txt,size=28,ink=0):d.text(pt,txt,fill=ink,font=ImageFont.truetype('msyh.ttc',size),anchor='mm')
  d.rectangle((165,55,1035,745),outline=80,width=3)
  for name,x,y,a,h,z in s['props']:
   d.rectangle([xy(x-a/2,y+h/2),xy(x+a/2,y-h/2)],fill=233,outline=140,width=3)
   label(xy(x,y+h*.3),name,21,110)
  label((600,26),s['title']+'    '+data['items'][n-1]['key'].upper()+'    '+str(int(s['lens']))+' mm')
  a,b=xy(*s['eye']);u,v=xy(*s['aim'])
  d.line((a,b,u,v),fill=80,width=5)
  d.polygon([(u,v),(u+.09*(a-u)+.04*(b-v),v+.09*(b-v)-.04*(a-u)),(u+.09*(a-u)-.04*(b-v),v+.09*(b-v)+.04*(a-u))],0)
  d.rectangle((a-43,b-20,a+43,b+20),fill=0);label((a,b),'机位',24,255)
  for m,pos in s['cast'].items():
   x,y=xy(*pos);d.ellipse((x-30,y-30,x+30,y+30),fill=0)
   label((x,y),{'4':'蓝巾','5':'青衣','3':'头领'}.get(m,people[m][-2:]),22,255)
  im.save(mapping(n));sheet.paste(im.resize((225,150)),((n-1)%4*300,(n-1)//4*150))
 sheet.save(w/'maps.png')
