from pathlib import Path
import sys, json, hashlib, subprocess as sp, time, cv2, numpy as np
from tools import video_review, shot_take
from tools.preview_handoff import digest
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
F=P/'ep01_hall080'
O=P/'ep01_hall076_cut'
T=P/'ep01_hall082_cut'
L=P/'ep01_hall082_pair'
W=I/'hall082'
V=W/'HallMatch01'
B=video_review.QUEUE/'ef4e7626aab444aea38b129d931ea163'
V.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_bytes())
def save(p,q):
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes((json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode())
 tmp.replace(p)
def sha(p):return digest(Path(p))
def ff(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','6',*map(str,a)],check=True)
plan=read(B/'review.json')['plan']
assert read(B/'clicked.json')['digest']==video_review.fingerprint(read(B/'review.json'))
assert plan['source_hash']==sha(F/'preview.json')=='3f0b020f65a83a36cd5e611d6290da322da2726263cd52d5d718866bc1e24ba9'
assert len(plan['rows'])==1 and plan['rows'][0]['group']==V.name and plan['rows'][0]['seconds']==9
d=read(O/'preview.json')
src=Path(d['video'])
assert sha(src)==d['sha256']
import av
from fractions import Fraction
Y=W/'edit'
Y.mkdir(exist_ok=True)
raw=V/'original.mp4'
assert sha(raw)==read(V/'video.json')['sha']
t0,t1=3272,3488
sub=I/'hall075/edit/text.ass'
assert '我去备酒菜' in sub.read_text(encoding='utf8')
take=V/'continuity.mp4'
assert sha(take)==read(V/'continuity.json')['sha256']
assert sha(V/'aligned.mp4')==read(V/'continuity.json')['sourceTake']=='386cb812a372cc60f6ad1dad21fea8a6244db46da0c720d84970b7aeadbf30ba'
vf=f'trim=end_frame=216,settb=1/24,setpts=N,setsar=1,ass={sub.as_posix()},setparams=range=tv:color_primaries=unknown:color_trc=unknown:colorspace=bt709'
ff('-i',take,'-vf',vf,'-frames:v',216,'-r',24,'-an','-c:v','libx264','-threads',8,'-preset','veryfast','-crf',11,'-g',48,'-x264-params','colorprim=undef:transfer=undef:colormatrix=bt709','-colorspace','bt709','-color_primaries','unknown','-color_trc','unknown','-pix_fmt','yuv420p',Y/'middle.mp4')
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
    assert qs.frames==216 and qs.codec_context.extradata==st.codec_context.extradata, (qs.frames,qs.codec_context.extradata,st.codec_context.extradata)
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
ff('-ss',133,'-i',video,'-t',16,'-c:v','libx264','-threads',6,'-crf',13,'-c:a','aac','-b:a','256k','-movflags','+faststart',Y/'review.mp4')
proof=dict(src=sha(src),take=sha(take),original=sha(raw),output=sha(video),clip=sha(Y/'review.mp4'),subtitle=sha(sub),timing=sha(V/'continuity.json'),edits=sha(W/'continuity.py'),export=sha(W/'splice.py'),patch=[t0,t1],unchanged=ok)
save(Y/'verified.json',proof);print(proof)
