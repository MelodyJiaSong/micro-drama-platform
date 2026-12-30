from pathlib import Path
import json,hashlib,sys,subprocess as sp,os
import re
E=Path("ai_videos/xianjian_retake/episodes/ep01")
P=E/'previews'
I=E/'_internal/island_v4'
W=I/'hall084'
O=P/'ep01_hall082_cut'
T=P/'ep01_hall084_cut'
A=I/'hall082'
read=lambda p:json.loads(Path(p).read_bytes())
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,doc):
 p=Path(p)
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes((json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode())
 tmp.replace(p)
from fractions import Fraction
import av
src=Path(read(O/'preview.json')['video'])
Y=I/'hall098/edit'
t0,t1=3855,4283
ff=lambda *args:sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
cuts=read(Y/'cuts.json')
sub=Y/'dialogue.ass'
header=(I/'inn054/reaction.ass').read_text(encoding='utf8').split('Dialogue:')[0]
cues=[dict(t=0,end=.17,text='啊不，几位大爷！还有什么吩咐？')]+read(P/'ep01_hall085/audio_preview.json')['cues']
sub.write_text(header+''.join(f"Dialogue: 0,0:00:{c['t']:05.2f},0:00:{c['end']:05.2f},Main,,0,0,0,,{c['text']}\n" for c in cues),encoding='utf8')
args=[];filters=''
for n,(key,path,a,b,h) in enumerate(cuts):
 assert sha(path)==h
 args+=['-i',path]
 filters+=f'[{n}:v]trim=start_frame={a}:end_frame={b},setsar=1,format=yuv420p,settb=1/24,setpts=N[x{n}];'
filters+=f'[x0][x1][x2]concat=n=3:v=1:a=0,settb=1/24,setpts=N,ass={sub.as_posix()},setparams=range=tv:color_primaries=unknown:color_trc=unknown:colorspace=bt709[out]'
ff(*args,'-filter_complex',filters,'-map','[out]','-r',24,'-an','-c:v','libx264','-threads','6','-preset','veryfast','-crf','11','-g','48','-x264-params','colorprim=undef:transfer=undef:colormatrix=bt709','-colorspace','bt709','-color_primaries','unknown','-color_trc','unknown','-pix_fmt','yuv420p',Y/'middle.mp4')
with av.open(str(src)) as m,av.open(str(Y/'pic.mp4'),'w') as dst:
 st=m.streams.video[0];outstream=dst.add_stream_from_template(st)
 total=0
 def emit(p,n):
  global total
  assert p.time_base==Fraction(1,12288)
  p.pts+=512*n;p.dts+=512*n
  assert p.dts==(total-2)*512,(p.dts,total)
  p.stream=outstream;dst.mux(p);total+=1
 for p in m.demux(st):
  if p.dts is None:continue
  k=p.pts//512
  if k==t0:
   assert p.is_keyframe
   with av.open(str(Y/'middle.mp4')) as q:
    qs=q.streams.video[0]
    assert qs.frames==(t1-t0) and qs.codec_context.extradata==st.codec_context.extradata, (qs.frames,qs.codec_context.extradata,st.codec_context.extradata)
    for x in q.demux(qs):
     if x.dts is not None:emit(x,k)
  if k==t1:assert p.is_keyframe
  if not t0<=k<t1:emit(p,0)
 assert total==8295
video=Y/'trial.mp4'
ff('-i',Y/'pic.mp4','-i',src,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',video)
def digest_packets(f):
 with av.open(str(f)) as v:
  m=hashlib.sha256();a=hashlib.sha256();frames=[]
  for p in v.demux():
   if p.pts is None:continue
   if p.stream.type=='audio':a.update(bytes(p))
   else:
    frames.append(p.pts//512)
    if not t0<=p.pts//512<t1:m.update(bytes(p))
  assert sorted(frames)==list(range(8295))
  return (len(frames),m.hexdigest(),a.hexdigest())
ok=digest_packets(video);assert ok==digest_packets(src)
print('unchanged audio, other frames',ok,flush=True)
ff('-xerror','-i',video,'-f','null','-')

save(Y/'verified.json',dict(src=sha(src),patch=[t0,t1],output=sha(video),subtitle=sha(sub),cuts=sha(Y/'cuts.json'),unchanged=ok))