from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn054')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn053_cut/preview.json')
src=Path(d['video'])
master=I/'inn046/mix.wav'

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
def hall():
 g=Path(read(I/'angles/native/edit.json')['sources'][1][0])
 for i,x in source(g,148,278):
  yield zoom(x[:468,54:886]) if i<236 else x
def plea():
 for k,x in source(src,5000,5096):
  yield zoom(x[:405,:720]) if 5000<=k<5065 else x
def column():
 bg=frame(src,5227)
 y,x=np.mgrid[0:720,1030:1280].astype('f')
 # Sample the part beyond the same post in the preceding shot, leaving the actor and lettering untouched.
 view=cv2.remap(bg,946+(x-1174)*.69,17+y*.68,cv2.INTER_LINEAR)
 view=cv2.GaussianBlur(view,(0,0),4.4).astype('f')*.91
 q=x-(1184-.021*y)
 smooth=lambda x:(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
 alpha=smooth((q+2.5)/5)[:,:,None]
 light=(1-.43*smooth((q+119)/102)+.27*np.exp(-((q+5)/3.5)**2))[:,:,None]
 rim=(np.exp(-((q+3)/2.7)**2))[:,:,None]*np.float32([8,15,22])
 for k,z in source(src,5246,5373):
  wood=z[:,1030:].astype('f')
  # Keep the foreground shoulder outside the lighting adjustment.
  mask=smooth((x-1059-np.maximum(y-550,0)*.56)/20)[:,:,None]
  wood=wood+(wood*(light-1)+rim)*mask
  z[:,1030:]=np.clip(wood*(1-alpha)+view*alpha+.5,0,255).astype('uint8')
  yield z
def remux():
 ranges={3390:3544,5000:5096,5246:5373}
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
      if pkt.dts is not None:emit(pkt,k-(24 if k>3390 else 0))
   if not any(l<=k<r for l,r in ranges.items()):emit(p,-24 if k>=3544 else 0)
  assert count==8295
 sp.run(['ffmpeg','-v','error','-y','-i',str(W/'pic.mp4'),'-i',str(W/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=16590000,asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart',str(W/'trial.mp4')],check=True)
if __name__=='__main__':
 import sys
 what=sys.argv[1:]
 ass=I/'inn046/one.ass'
 if not what or 'hall' in what:
  patch(3390,hall(),f',eq=saturation=.91:brightness=.003,setpts=PTS+3414,ass={ass.as_posix()},setpts=PTS-STARTPTS')
 if not what or 'plea' in what:
  a=W/'reaction.ass'
  a.write_text(ass.read_text(encoding='utf-8').replace('0:03:29.09,0:03:33.15','0:03:29.09,0:03:31.02'),encoding='utf-8')
  patch(5000,plea(),f',setpts=PTS+5000,ass={a.as_posix()},setpts=PTS-STARTPTS')
 if not what or 'column' in what:patch(5246,column())
 remux()

