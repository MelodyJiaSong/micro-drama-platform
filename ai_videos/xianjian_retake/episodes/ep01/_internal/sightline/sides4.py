from film4 import *
from PIL import Image,ImageDraw
import io
def photo(src,ts,width=383):
 data=ffcmd('-ss',ts,'-i',src,'-map','0:v','-frames:v',1,'-vf','scale='+str(width)+':-2','-f','image2pipe','-vcodec','png','-')
 im=Image.open(io.BytesIO(data));im.load();return im
def samples(f,ts,n,width=383,tag='notes'):
 imgs=[photo(f,x,width)for x in ts];w,h=imgs[0].size
 output=Image.new('RGB',(n*w,((len(ts)+n-1)//n)*(h+20)),(16,19,21));dw=ImageDraw.Draw(output)
 for ix,(i,u)in enumerate(zip(imgs,ts)):
  x=(ix%n)*w;y=ix//n*(h+20);output.paste(i,(x,y))
  dw.text((x+5,y+h+2),'%5.2f s'%u,(247,248,236))
 output.save(q/(tag+'.jpg'),quality=95)
if __name__=='__main__':
 u=sys.argv[1];tag=sys.argv[2];src=movie(2)if u=='cut'else root/source(u)
 samples(src,[float(x)for x in sys.argv[3:]],3,380,tag)
