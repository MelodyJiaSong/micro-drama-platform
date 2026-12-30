from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn055')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn054_cut/preview.json')
src=Path(d['video'])
master=I/'inn054/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))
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
 for img in imgs:pipe.stdin.write(img.tobytes())
 pipe.stdin.close()
 assert pipe.wait()==0
 with av.open(str(out)) as v:
  print(k,v.streams.video[0].frames,v.streams.video[0].codec_context.extradata.hex())
def remux():
 ranges={3520:3568,4542:4568,4622:4703}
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

def edit(k,end):
 for i,x in source(src,k,end):
  if 3520<=i<3549:yield zoom(x[:378,48:720])
  elif 4542<=i<4568:yield zoom(x[42:528,292:1156])
  elif 4622<=i<4673:yield zoom(x[38:443,295:1015])
  else:yield x
def sound():
 a=sf.read(master,dtype='float32')[0]
 s,e=3490*2000,3520*2000
 bed=sf.read(I/'ferry/01beds.wav',start=s+48000,stop=e+48000,dtype='float32')[0]
 t=np.arange(e-s)[:,None]/2000+3490
 a[s:e]=bed+(a[s:e]-bed)*(.31+.69*np.cos((t-3490)/30*np.pi*.5)**2)*np.sin(np.clip((3520-t)/4,0,1)*np.pi*.5)**2
 tail=sf.read(W/'end.wav',start=68004,stop=94004,dtype='float32')[0]
 u=np.arange(len(tail))[:,None]/2000-4
 a[e-8000:e+18000]+=tail*.60*np.sin(np.clip((u+4)/4,0,1)*np.pi*.5)**2*np.cos(np.clip(u/9,0,1)*np.pi*.5)**2
 sf.write(W/'mix.wav',a,48000,subtype='FLOAT')
 sf.write(W/'review.wav',a[3454*2000:3593*2000],48000)
if __name__=='__main__':
 sound()
 ass=I/'inn046/one.ass'
 q=W/'short.ass'
 q.write_text(ass.read_text(encoding='utf8').replace('0:02:27.87,0:02:30.94','0:02:27.87,0:02:28.87'),encoding='utf8')
 for k,end in [(3520,3568),(4542,4568),(4622,4703)]:
  patch(k,edit(k,end),f',setpts=PTS+{k+24},ass={q.as_posix()},setpts=PTS-STARTPTS' if k!=4622 else '')
 remux()

