
from .route import W,I,src,sha,save,ff,d,frame0,frame1,media,composite,sp,cv2,np,samples,A,entry,x0,y0,cw,ch
import av,hashlib
from fractions import Fraction

# Keep the exact text, font and the 18 visible frames of the episode subtitle.
sub=media/'dialogue.ass'
text=(I/'inn054/reaction.ass').read_text(encoding='utf8')
line=next(r for r in text.splitlines() if '保管让您宾至如归' in r)
header=text.split('Dialogue:')[0]
sub.write_text(header+line.replace('0:02:54.49,0:02:56.61','0:00:00.00,0:00:00.75')+'\n',encoding='utf8')
assert all((n<4215)==(np.count_nonzero(im[642:673,415:833].min(2)>214)>1800) for n,im in samples.items())
assert '0:00:00.00,0:00:00.75' in sub.read_text(encoding='utf8')
filt=f'format=yuv420p,setsar=1,ass={sub.as_posix()},setparams=range=tv:color_primaries=unknown:color_trc=unknown:colorspace=bt709'
args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-r','24','-s','1280x720','-i','pipe:0','-vf',filt,
      '-an','-c:v','libx264','-threads','6','-preset','veryfast','-crf','11','-g','48',
      '-x264-params','colorprim=undef:transfer=undef:colormatrix=bt709','-colorspace','bt709','-color_primaries','unknown',
      '-color_trc','unknown','-pix_fmt','yuv420p',str(media/'middle.mp4')]
with sp.Popen(args,stdin=sp.PIPE) as encoder:
    for i in range(frame0,frame1):
        im=composite(i)
        assert im.shape==(720,1280,3)
        encoder.stdin.write(im.tobytes())
        if not (i-frame0)%16:print(i,flush=True)
    encoder.stdin.close()
    assert encoder.wait()==0
print('encoded',sha(media/'middle.mp4'),flush=True)
Y=media
t0,t1=frame0,frame1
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

ff('-ss',136,'-i',video,'-t',45,'-c:v','libx264','-threads',6,'-preset','veryfast','-crf',13,'-c:a','aac','-b:a','256k','-movflags','+faststart',Y/'review.mp4')
proof=dict(src=sha(src),patch=[t0,t1],gateFrames=[min(entry),max(entry)],window=[x0,y0,cw,ch],
           output=sha(video),clip=sha(Y/'review.mp4'),subtitle=sha(sub),take=sha(Y/'middle.mp4'),
           edits=sha(W/'route.py'),matte=sha(W/'matte.py'),export=sha(W/'splice.py'),unchanged=ok)
save(Y/'verified.json',proof);print(proof)
