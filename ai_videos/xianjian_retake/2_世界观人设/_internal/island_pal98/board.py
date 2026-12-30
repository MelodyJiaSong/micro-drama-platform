from survey import *
from PIL import ImageDraw
def board(name,files,n=4):
 im=Image.new('RGB',(320*n,220*((len(files)+n-1)//n)));pen=ImageDraw.Draw(im)
 for i,(f,msg) in enumerate(files):
  x=i%n*320;y=i//n*220;im.paste(Image.open(f),(x,y));pen.text((x+5,y+200),msg)
 im.save(root/(name+'.jpg'),quality=94)
def seq(ch,start,end,r=1):
 for i in range(start,end+1):
  path=root/f'game/chapter{ch}/{r}/{i}/play.json'
  if not path.exists():continue
  log=json.loads(path.read_bytes())['actions']
  for a in log:
   yield path.parent/a['frame'],str(i)+' '+str(a['map'])+' '+str(list(map(int,a['uv'])))
if __name__=='__main__':
 for name,ch,a,b in [('bridge',22,265,276),('temple',22,277,291),('maze',22,199,248),('meadow',22,249,264),('after',23,379,390),('landing',22,193,198)]:
  data=list(seq(ch,a,b,2)) or list(seq(ch,a,b))
  if data:board(name,[data[i*(len(data)-1)//19]for i in range(20)])