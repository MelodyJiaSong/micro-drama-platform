from pathlib import Path
import json,sys,os,subprocess,hashlib,shutil,math
from PIL import Image,ImageDraw,ImageFont
I=Path(__file__).resolve().parent;E=I.parents[1];D=E.parents[1];A=D/'2_世界观人设';R=D.parents[1]
os.chdir(R)
def rd(p):return json.loads(Path(p).read_text('utf-8-sig'))
def wr(p,v):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
def rel(p):return Path(p).resolve().relative_to(R).as_posix()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
P=E/'previews/ep03_arc_v4/audio_preview.json';O=rd(P)
def fold(k):
 if k.isnumeric():k='bg'+k
 if k.startswith('bg'):return next((A/'background/yuhang').glob(k+'_*'))
 if k[0]in 'cp' and k[1:].isnumeric():return next((A/('characters' if k[0]=='c' else 'props')).glob(k+'_*'))
 return A/'background/xianling/palace_v3'/k
def img(k):
 p=fold(k);return p/(p.name+'.png')
def grid(name,pairs,n=4,w=220,h=127):
 x=Image.new('RGB',(w*n,(h+20)*math.ceil(len(pairs)/n)),(34,34,34));d=ImageDraw.Draw(x);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
 for j,(tag,p)in enumerate(pairs):
  im=Image.open(p);im.thumbnail((w-2,h));u=j%n*w;v=j//n*(h+20);x.paste(im,(u+(w-im.width)//2,v));d.text((u+1,v+h),tag[:27],font=font)
 x.save(I/(name+'.jpg'),quality=88)
if __name__=='__main__':
 for k in range(23,44):
  items=[x for x in O['items'] if x['chapter']=='s'+str(k)]
  print(k,' | '.join(z['detail']for z in items))
 grid('objects',[(k,img(k))for k in ['p12','p13','p14','p15','p16','p17','p18','p19','p20','p21','p22','p23','p24','p25','p9']]+[(k+' game',fold(k)/'_internal/game.png')for k in ['p18','p19','p20']],3,256,135)
 grid('isle',[(f.stem,f)for f in sorted((A/'background/xianling/palace_v3').glob('*/*.png'))],5,195,104)
 grid('town',[(f.stem,f)for f in sorted((A/'background/yuhang').glob('*/*.png'))if int(f.stem.split('_')[0][2:])<60],5,190,104)
 grid('people',[(k,fold(k)/'views'/(fold(k).name+'_views.png'))for k in ['c1','c2','c3','c4','c5','c9','c18','c19','c24','c26','c28','c29','c31','c33','c34']],5,225,143)
 for l,s in enumerate([O['items'][:40],O['items'][40:76],O['items'][76:110],O['items'][110:]]):grid('st'+str(l),[(z['chapter']+' '+z['title'],z['image'])for z in s],6,164,91)
