from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn068')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn056_cut/preview.json')
src=Path(d['video'])
master=I/'inn056/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn068_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups']
from tools import video_review as vr
from tools.preview_handoff import check
A=F/'audio_preview.json'
U=I/'inn056';V=I/'inn067'
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'

cv2.setNumThreads(3)
Y,X=np.indices((720,1280),np.float32)
def fill(a,p,v=255):cv2.fillPoly(a,[np.array(p,np.int32)],v)
def clamp(x):return np.clip(x,0,1)
def smooth(x,s):return cv2.GaussianBlur(x,(0,0),s)
def layer(fg,bg,a):return np.clip(bg+(fg.astype('float32')-bg)*a[:,:,None],0,255).astype('uint8')
def warp(x,y,plate):return cv2.remap(plate,x.astype(np.float32),y.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def polyline(a,l,r):
 p=[(x,y) for y,x in l]+[(x,y) for y,x in r[::-1]];fill(a,p)
def ellipse(a,c,s,angle=0):cv2.ellipse(a,c,s,angle,0,360,255,-1)
def keepbig(a,minarea=55):
 n,l,stats,_=cv2.connectedComponentsWithStats(a,8);valid=(stats[:,4]>=minarea);valid[0]=False
 return (valid[l]*255).astype('uint8')
def plate(k):
 second=k=='R06'
 m=cv2.resize(cv2.imread(str(V/'master.png')),(1280,720),interpolation=cv2.INTER_AREA)
 m=smooth(m,1.0)
 # The retained camera faces the opening squarely. Reproject the empty
 # set with the threshold behind both actors and a separate door gap.
 l=858 if second else 978
 r=1028 if second else 1128
 a=80 if second else 205
 mx=np.interp(X,[0,a, l-34,l,r,1184,1279],[0,132,811,848,1033,1080,1200])
 step=524 if second else 516
 offset=(np.minimum(mx,838)-128)*.066+452
 my=offset+(Y-step)*(1.12 if second else 1.18)
 # preserve sky/yard in old shot, replace support right of actor 
 top=np.where(X<r, (Y-50)*.998, (Y-52)*1.05)
 my=np.where(X>l-39,my*clamp((Y-325)/175)+top*clamp((500-Y)/175),my)
 # keep original door and old front lintel
 a1=clamp((X-l+2.0)/3)*clamp((Y-49)/5)
 if second:a1*=clamp((X-910)/22+clamp((Y-491)/32))
 a2=clamp((Y-step+1.5)/2.5)*clamp((X-a+1)/2)
 weight=np.maximum(a1,a2)
 if second:
  # actual adjacent courtyard remains visible
  weight=np.maximum(weight,clamp((Y-559)/6)*clamp((X-830)/3)*clamp((1046-X)/5))
 weight*=clamp((1185-X)/4)
 # retain door ends until they meet the new floor
 weight=np.maximum(weight,clamp((Y-649+np.maximum(75-X,X-1195)*.50)/2))
 weight=np.maximum(weight,clamp((Y-517)/5)*clamp((X-73)/3)*clamp((a+1-X)/2)) if not second else np.maximum(weight,clamp((Y-523)/4)*clamp((X-74)/3)*clamp((a+1-X)/2))
 if not second:weight=np.where((Y<551)&(X<205)&(X>72),0,weight)
 mx=np.where((X<a)&(Y>635),132+(a-X)*.9,mx)
 my=np.where((X<a)&(Y>635),452+(Y-step)*(1.12 if second else 1.18),my)
 clean=warp(mx,my,m)
 clean=np.clip(clean.astype(np.float32)*[.89,.86,.82]+[5,4,4],0,255).astype('uint8')
 if not second:
  # left post terminates on the mirrored stone base of the same set
  xm=848+(203-X)*1.25
  ym=490+(Y-552)*1.49
  left=warp(xm,ym,m)
  sel=clamp((Y-544)/10)*clamp((X-73)/4)*clamp((203+clamp((Y-551)/20)*31-X)/3)*clamp((658-Y)/4)
  clean=layer((left*.58).astype('uint8'),clean,sel)
  weight=np.maximum(weight,sel)
  clean[656:]=smooth(clean[656:],1.2)
  weight=np.maximum(weight,clamp((Y-563)/2)*clamp((X-74)/2)*clamp((230-X)/4))
 else:
  xm=848+(137-X)*1.18
  ym=490+(Y-550)*1.47
  left=warp(xm,ym,m)
  sel=clamp((Y-45)/7)*clamp((X-73)/4)*clamp((137+clamp((Y-550)/20)*33-X)/3)*clamp((661-Y)/4)
  clean=layer((left*.63).astype('uint8'),clean,sel)
  weight=np.maximum(weight,sel)
 # cast contact shadows locally
 shade=np.ones_like(X)
 def shadow(u,v,w,h,factor):
  shade[:]*=1-factor*np.exp(-((X-u)**2/w**2+(Y-v)**2/h**2))
 if second:
  shadow(123,658,89,15,.69);shadow(796,648,189,37,.72);shadow(662,663,117,9,.62);shadow(761,697,119,54,.5)
 else:
  shadow(342,674,87,13,.57);shadow(419,669,82,12,.59);shadow(840,661,168,22,.65);shadow(670,650,115,10,.67)
  shadow(176,655,101,15,.63);shadow(345,677,39,5,.63);shadow(416,662,60,6,.54);shadow(822,664,159,6,.55)
 shadow(l,494,55,135,.46);shadow(l-33,626,48,55,.5)
 return (clean*shade[:,:,None]).astype('uint8'),weight
def matte(k,i,x):
 a=np.zeros(x.shape[:2],np.uint8)
 # nearest edge of the cloak and shoe against warm stone
 if k=='R05':
  y=x[503:661,555:990].astype(np.int16)
  b,g,r=cv2.split(y)
  keep=((r-b<14)&(g<153))|((g<79)&(r<121))|((r-g>32)&(g<103))
  keep[:,395:]=False
  keep[141:,:177]=False
  keep[154:,:]=False
  keep[123:,:25]=False
  keep[:75,:167]&= (g[:75,:167]<85)
  keep[75:102,:133]=False
  keep[:125,:27]=False
  keep[:,:16]=False
  keep[:61,:110]=False
  z=keep.astype('uint8')*255
  z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((6,6),np.uint8))
  a[503:661,555:990]=keepbig(z,160)
  # sole and ankle 
  fill(a,[(573,587),(576,574),(584,574),(590,588),(600,605),(621,613),(646,614),(662,609),(713,605),(746,592),(925,582),(946,615),(942,656),(738,657),(700,646),(584,647),(575,619)])
  fill(a,[(835,565),(875,540),(889,500),(980,498),(979,545),(960,572),(944,590),(945,633),(911,646),(800,630)])
  a[638:659,678:927]=np.where((x[638:659,678:927,1]<77)|(x[638:659,678:927,2].astype(float)-x[638:659,678:927,0]<10),255,0)
  a[659:661,540:960]=0
  a[650:658,555:673]=0
  ellipse(a,(946,643),(19,16))
  ellipse(a,(936,618),(12,13))
  a[645:661,570:730]=0
  fill(a,[(584,644),(700,644),(730,640),(737,655),(712,657),(701,646),(590,647)])
  # legs in front of sill
  y=x[507:661,265:510]
  z=(y[:,:,1]<68).astype('uint8')*255
  a[507:661,265:510]=keepbig(cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),510)
  a[642:661,265:510]&=((x[642:661,265:510,1]<49)*255).astype(np.uint8)
  a[635:661,367:394]=0 if i<113 else a[635:661,367:394]
 else:
  # anchored boot, hem, gourd and sleeve
  fill(a,[(543,591),(549,583),(556,583),(565,590),(586,612),(599,620),(625,622),(653,615),(677,602),(708,587),(740,575),(773,553),(782,501),(902,501),(893,556),(885,575),(884,594),(905,628),(901,640),(914,655),(924,700),(925,719),(739,719),(717,705),(706,685),(710,676),(692,658),(606,658),(597,670),(581,665),(559,638),(542,603)])
  ellipse(a,(899,623),(16,16));ellipse(a,(896,601),(10,15))
  y=x[510:648,618:830].astype(np.int16)
  b,g,r=cv2.split(y)
  z=(((r-b<13)&(g<140))|((g<88)&(r<109))).astype('uint8')*255
  z[:93,:80]=0
  z[:70,:100]=0
  z[:98,:137]&=np.where(g[:98,:137]<96,255,0).astype('uint8')
  z[80:,:]=0
  a[510:648,618:830]|=keepbig(cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),80)
  # hand and apron
  h=lambda z:round(np.interp(i,[16,40,65,82,100,126,142],z))
  side=h([204,195,188,192,199,192,192]);right=h([478,476,475,472,469,463,463])
  yc=h([619,620,612,606,603,603,603]);d0=h([459,461,461,458,450,443,443])
  # contour the near edge of the light tunic separately from his fist
  cloth=h([443,444,445,444,443,444,444])
  polyline(a,[(506,side-12),(555,side-5),(yc-24,side-1),(yc,214),(693,201),(701,223),(720,225)],[(506,cloth-12),(573,cloth-4),(634,cloth+6),(676,cloth+11),(681,445),(720,446)])
  skin=x[509:585,411:495].astype('int16');b,g,r=cv2.split(skin)
  patch0=(((r-g>24)&(g-b>6))|((r<72)&(g<50))).astype('uint8')*255
  patch0[:,right-411+4:]=0
  a[509:585,411:495]|=keepbig(cv2.morphologyEx(patch0,cv2.MORPH_CLOSE,np.ones((4,4),np.uint8)),80)
  a[556:619,170:213]|=np.where(x[556:619,170:213,2].astype(float)-x[556:619,170:213,1]>21,255,0).astype('uint8')
 return a
def comp(k,i,x,bg):
 p,w=bg
 if k=='R05':
  yy,xx=np.ogrid[610:671,590:651]
  f=clamp((16-np.hypot(xx-619,yy-641.5))/4.3)[...,None]
  area=x[610:671,590:651]
  area[:]=np.rint(area*(1-f)+x[609:670,616:677].copy()*f).astype(np.uint8)
 a=matte(k,i,x)
 if k=='R05':
  # reveal the front of the shoes below the old threshold
  for l,r in [(290,363),(373,486)]:

   row=np.where(a[654,l:r]>0)[0]
   if len(row)<4:continue
   c=int(row.mean())+l;wid=(row[-1]-row[0]+1)/2
   if l==290 or (l==373 and wid<26):
    wid=np.clip(wid,12,20)
    if l==373 and i<4:continue
    height=21 if l==290 else int(np.interp(i,[3,5,110,118,122,220,235],[7,15,15,9,6,7,10]))
    for j in range(height):
     rad=round((wid+2*np.sin(j/height*3))*(1-(max(0,j-height*.6)/(.45*height))**2)**.5)
     center=c+round((.12 if l==290 else .29)*j)
     q=x[649+j//5:650+j//5,c-int(wid)+3:c+int(wid)-3]
     x[655+j,center-rad-2:center+rad+2]=cv2.resize(q,(2*rad+4,1))[0]*(1-.022*j)
     a[655+j,l:r]=0
     a[655+j,center-rad:center+rad]=255
  # anti-alias lower edge of a robe cut off by foreground beam
  a[657:670,637:970]=0
  for t in range(6):
   x[657+t,660:952]=x[655-t,660:952]*(.83-t*.09)
   a[657+t,660:952]=a[656,660:952]
  a[657:670,930:970]=0
  x[663:668,650:944]=np.array([17,16,16]);a[660:670,650:944]=0
  a[659:,300:492]&=np.where(x[659:,300:492,1]<50,255,0).astype('uint8')
  a[655:665,648:944]=cv2.morphologyEx(a[655:665,648:944],cv2.MORPH_OPEN,np.ones((3,7),np.uint8))
 alpha=smooth(a.astype(np.float32)/255,1.1)
 result=layer(p,x,w*(1-alpha))
 if k=='R05':
  # blend boundaries below the left plinth and at the cast shadow
  result[658:,187:220]=smooth(result[658:,187:220],3)
  result[657:664,703:921]=smooth(result[657:664,703:921],1.4)
 # match the warm flush under the afternoon key
 cx,cy=(931,425) if k=='R05' else (837,401)
 z=result[cy-26:cy+25,cx-36:cx+37]
 y0,x0=np.ogrid[-26:25,-36:37]
 weight=np.exp(-((y0-2)**2/120+x0**2/500))*clamp((z[:,:,2].astype(float)-z[:,:,0]-20)/30)
 z[:]=np.clip(z+weight[:,:,None]*np.array([0,-2.8,6.4]),0,255)
 # rectify small lens and framing differences near the post without clipping either actor
 if k=='R05':xmap=np.interp(X,[0,152,477,1086,1184,1279],[0,152,519,1128,1184,1279])
 else:xmap=np.interp(X,[0,448,570,1056,1184,1279],[0,448,542,1028,1184,1279])
 return cv2.remap(result,xmap.astype(np.float32),Y,cv2.INTER_CUBIC)
def demo():
 for k,sel in [('R05',[0,25,48,78,89,130,205,244]),('R06',[16,54,79,105,140])]:
  bg=plate(k)
  c=cv2.VideoCapture(str(raw(k)))
  for i in range(sel[-1]+1):
   ok,x=c.read()
   if i in sel:
    out=comp(k,i,x,bg);cv2.imwrite(str(W/f'{k}-{i}.jpg'),out,[1,96])
  c.release()
from fractions import Fraction

def source(path,start,end):
 c=cv2.VideoCapture(str(path))
 c.set(1,start)
 for i in range(start,end):
  ok,img=c.read()
  assert ok and img.shape==(720,1280,3)
  yield i,img
 c.release()
def frame(path,i):return next(source(path,i,i+1))[1]
def zoom(x):return cv2.resize(x,(1280,720),interpolation=cv2.INTER_LANCZOS4)
def patch(k,imgs,filterstr=''):
 out=W/f'part{k}.mp4'
 pipe=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-vf','format=yuv420p,setsar=1'+filterstr,'-c:v','libx264','-threads','10','-preset','veryfast','-crf','11','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',str(out)],stdin=sp.PIPE)
 try:
  for img in imgs:pipe.stdin.write(img.tobytes())
 finally:pipe.stdin.close()
 assert pipe.wait()==0
 with av.open(str(out)) as v:
  print(k,v.streams.video[0].frames,flush=True)
def remux():
 ranges={4976:5349}
 with av.open(str(src)) as m,av.open(str(W/'pic.mp4'),'w') as dst:
  st=m.streams.video[0]
  out=dst.add_stream_from_template(st)
  tb=Fraction(1,12288)
  assert st.time_base==tb
  count=0
  def emit(p,n):
   nonlocal count
   assert p.time_base==tb
   p.pts+=512*n;p.dts+=512*n
   assert p.dts==(count-2)*512,(p.pts,p.dts,count)
   p.stream=out;dst.mux(p);count+=1
  for p in m.demux(st):
   if p.dts is None:continue
   k=p.pts//512
   if k in ranges:
    assert p.is_keyframe
    with av.open(str(W/f'part{k}.mp4')) as q:
     qs=q.streams.video[0]
     assert qs.codec_context.extradata==st.codec_context.extradata
     for pkt in q.demux(qs):
      if pkt.dts is not None:emit(pkt,k)
   if not any(l<=k<r for l,r in ranges.items()):emit(p,0)
  assert count==8295

 sp.run(['ffmpeg','-v','error','-y','-i',str(W/'pic.mp4'),'-i',str(src),'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',str(W/'trial.mp4')],check=True)
def roll(k,start,count):
 bg=plate(k)
 for i,x in source(raw(k),start,start+count):
  yield comp(k,i,x,bg)
def sitting():
 yield from roll("R05",0,246)
 yield from roll("R06",16,127)
if __name__=='__main__':
 assert sha(src)==d['sha256']
 patch(4976,sitting(),',ass='+(U/'dialogue4976.ass').as_posix())
 remux()
 print('trial',sha(W/'trial.mp4'))
