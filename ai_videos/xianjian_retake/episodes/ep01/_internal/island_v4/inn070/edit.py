from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn068_cut/preview.json')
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
F=P/'ep01_inn070_bg'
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
assert sha(A)==read(W/'link.json')['plan']
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'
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

def sound(blocks):
 a=sf.read(master,dtype='float32')[0]
 music=sf.read(I/'ferry/01beds.wav',dtype='float32')[0]
 for k,s,e,start,trim in blocks:
  ia=s*2000;ib=e*2000
  x=a[ia:ib]
  b=music[ia+48000:ib+48000]
  v=dialogue(k,start)[:ib-ia]
  assert len(v)==len(x)
  gain=10**((p90(x-b)-p90(v)+trim)/20)
  print(k,'dB',p90(x-b),p90(v),gain)
  t=np.arange(len(x))[:,None]
  w=np.sin(np.clip(np.minimum(t,len(x)-t-1)/2400,0,1)*np.pi/2)**2
  if k=='BG02':w[:2400]=1
  if k=='BG01':w[-2400:]=1
  y=b+v*gain
  if k=='BG01':y[-2800:]=b[-2800:]+(y[-2800:]-b[-2800:])*np.linspace(1,0,2800)[:,None]
  if k=='BG02':y[:2000]=b[:2000]+(y[:2000]-b[:2000])*np.linspace(0,1,2000)[:,None]
  a[ia:ib]=x*(1-w)+y*w
 sf.write(W/'mix.wav',a,48000,subtype='FLOAT')
 sf.write(W/'beg.wav',a[4900*2000:5372*2000],48000)


if __name__=='__main__':
 sound([('BG01',4976,5222,17,0),('BG02',5222,5349,14,-.65)])
 off=246/24
 render(4976,[take('BG01',17,246),take('BG02',14,127)],[
  (.40,3.15,'哎呀，没酒喝我一步也走不动。'),(3.58,4.98,'你就行行好吧。'),
  (5.27,6.22,'不成，不成！'),(6.43,8.05,'给婶婶知道了，我准挨骂。'),(8.50,9.53,'你赶快走吧。'),
  (off+.51,off+2.30,'拜托嘛，小兄弟。'),(off+2.74,off+5.1,'我只要喝一小口就行了。')])
 remux()

