from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn056')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn055_cut/preview.json')
src=Path(d['video'])
master=I/'inn055/mix.wav'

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
F=P/'ep01_inn056_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)
old=read(P/'ep01_inn053/preview.json')['seedance']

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
 ranges={3272:3721,4542:4568,4622:4703,4976:5349}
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
 sp.run(['ffmpeg','-v','error','-y','-i',str(W/'pic.mp4'),'-i',str(W/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=16590000,asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart',str(W/'trial.mp4')],check=True)


def dialogue(k,start=0):
 path=W/k/'original.mp4'
 p=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-'])
 return np.frombuffer(p,np.float32).reshape(-1,2)[start*2000:]
def db(y):return 10*np.log10((y**2).mean()+1e-10)
def p90(y):
 a=y[:len(y)//4800*4800].reshape(-1,4800,2)
 return np.percentile(10*np.log10((a**2).mean(axis=(1,2))+1e-10),90)
def report(k):
 y=dialogue(k)
 print(k,db(y),p90(y))
 print(' '.join(str(round(db(y[i:i+4800]))) for i in range(0,len(y),4800)))
def mix(blocks):
 a=sf.read(master,dtype='float32')[0]
 music=sf.read(I/'ferry/01beds.wav',dtype='float32')[0]
 for k,s,e,start,trim in blocks:
  ia=s*2000;ib=e*2000
  x=a[ia:ib]
  b=music[ia+48000:ib+48000]
  if k=='R01':
   theta=np.clip((np.arange(ia,ib)[:,None]/48000-141.35)/.2,0,1)*np.pi/2
   b=music[ia:ib]*np.cos(theta)+b*np.sin(theta)
  v=dialogue(k,start)[:ib-ia]
  assert len(v)==len(x)
  gain=10**((p90(x-b)-p90(v)+trim)/20)
  print(k,'dB',p90(x-b),p90(v),gain)
  t=np.arange(len(x))[:,None]
  w=np.sin(np.clip(np.minimum(t,len(x)-t-1)/2640,0,1)*np.pi/2)**2
  if k in ('R02','R06'):w[:2640]=1
  if k in ('R01','R05'):w[-2640:]=1
  if k=='R02':
   gain0=10**((p90(x[:145000]-b[:145000])-p90(v[:145000])-.5)/20)
   gain=gain+(gain0-gain)*np.clip((181000-t)/30000,0,1)
  if k=='R05':
   # Match the sigh to the original voice from the preceding exchange.
   sigh=sf.read(W/'begdry.wav',dtype='float32',start=round(5.04*48000),stop=round(5.706*48000))[0]
   v=v.copy()
   end=round(.881*48000)
   m=len(sigh)
   ramp=np.sin(np.linspace(0,np.pi/2,1650))**2
   sigh[:1650]*=ramp[:,None];sigh[-1650:]*=ramp[::-1,None]
   v[:end-m]=0
   v[end-m:end]=sigh*1.76/gain
   v[end:end+700]*=np.linspace(0,1,700)[:,None]
   # Keep the original speech, remove the step impacts before/after the lines.
   ts=t/48000.
   gain=gain*np.clip((ts-.09)/.08,0,1)*np.clip((8.664-ts)/.033,0,1)
   gain=gain*(1-.92*np.clip((.135-np.abs(ts-4.84))/.065,0,1))
  if k=='R06':
   gain=gain*np.clip((t/48000-.39)/.26,0,1)
  y=b+v*gain
  if k in ('R01','R05'):y[-1920:]=b[-1920:]+(y[-1920:]-b[-1920:])*np.linspace(1,0,1920)[:,None]
  if k in ('R02','R06'):y[:1440]=b[:1440]+(y[:1440]-b[:1440])*np.linspace(0,1,1440)[:,None]
  a[ia:ib]=x*(1-w)+y*w
 # Keep the courtyard bed, soften the offscreen approach and remove the wooden impacts.
 i=4570*2000;j=4696*2000
 dry=a[i:j]-music[i+48000:j+48000]
 ts=np.arange(j-i)/48000
 w=np.interp(ts,[0,1.7,1.90,2.00,2.18,2.46,2.57,2.77,3.2,4.32,4.85],[1,1,.65,.09,.1,.4,.13,.18,.26,.36,1])
 a[i:j]=music[i+48000:j+48000]+dry*w[:,None]
 sf.write(W/'newtap.wav',a[4520*2000:4710*2000],48000)
 sf.write(W/'mix.wav',a,48000,subtype='FLOAT')
 for key,j,h in [('welcome',3240,3721),('beg',4920,5380)]:
  sf.write(W/(key+'.wav'),a[2000*j:2000*h],48000)
def orig(s,e):
 for _,im in source(src,s,e):yield im
def take(k,s,n):
 for _,im in source(W/k/'original.mp4',s,s+n):yield im
def assline(t):
 return '0:%02d:%05.2f'%(t//60,t%60)
def render(s,parts,subtitles):
 def frames():
  for part in parts:yield from part
 text=(I/'inn046/one.ass').read_text(encoding='utf8').split('Dialogue:')[0]
 for st,en,line in subtitles:
  text+=f'Dialogue: 0,{assline(st)},{assline(en)},Main,,0,0,0,,{line}\n'
 path=W/f'dialogue{s}.ass';path.write_text(text,encoding='utf8')
 patch(s,frames(),f',ass={path.as_posix()}' if subtitles else '')
def ask():
 render(4542,[take('R04',0,26)],[(0,1.084,'快把门口那个要饭的赶走，别耽误咱们做生意。')])
 render(4622,[take('R04',42,51),orig(4673,4703)],[])

def cleanboot():
 y,x=np.ogrid[610:671,590:651]
 w=np.clip((16-np.hypot(x-619,y-641.5))/4.3,0,1)[...,None]
 for im in take('R05',0,246):
  area=im[610:671,590:651]
  # Sample adjacent fabric and floor from this same frame, matching the ankle seam.
  patch=im[609:670,616:677].copy()
  area[:]=np.rint(area*(1-w)+patch*w).astype(np.uint8)
  yield im
def hall():
 off=(3408-3272)/24
 render(3272,[orig(3272,3298),take('R01',0,110),take('R02',9,278),orig(3686,3721)],[
  (1.24,3.24,'嘿，几位客官，里边请！'),
  (off+.16,off+2.88,'逍遥，替我招呼着。我去备酒菜。'),
  (off+4,off+6.95,'小二。这间客栈，我们包了。'),
  (off+7.65,off+11.54,'除了老板、伙计，其余的人，都请出去。')])
def yard():
 off=246/24
 render(4976,[cleanboot(),take('R06',16,127)],[
  (.16,3.05,'哎呀，没酒喝我一步也走不动。'),
  (3.32,4.73,'你就行行好吧。'),
  (5.26,7.98,'不成，不成！给婶婶知道了，我准挨骂。'),
  (7.98,8.82,'你赶快走吧。'),
  (off+.68,off+2.55,'拜托嘛，小兄弟。'),
  (off+2.99,off+4.92,'我只要喝一小口就行了。')])
def sound():
 mix([('R01',3298,3408,0,-.4),('R02',3408,3686,9,0),('R05',4976,5222,0,0),('R06',5222,5349,16,-.4)])

if __name__=='__main__':
 sound()

