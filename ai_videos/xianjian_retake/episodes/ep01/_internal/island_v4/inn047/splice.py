from confirm import *
import subprocess
insert=B/'silent.mp4'
out=B/'ep01.mp4'
def create():
 with av.open(str(S))as s:
  x=[f.to_ndarray(format='yuv420p') for j,f in enumerate(s.decode(video=0))if LO<=j<=HI]
 assert len(x)==28
 data=[]
 for j in range(LAST-FIRST):
  k,t=divmod(j*3,4)
  data.append((x[k] if not t else cv2.addWeighted(x[k],1-t/4,x[k+1],t/4,0)).tobytes())
 subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','24','-i','-','-vf','hflip,eq=saturation=.78:brightness=-.025,setsar=1','-an','-c:v','libx264','-preset','veryfast','-threads:v','10','-crf','11','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(insert)],input=b''.join(data),check=True)
def splice():
 with av.open(str(V))as v,av.open(str(insert))as clip,av.open(str(out),'w',options={'movflags':'+faststart'})as dest:
  st=v.streams.video[0];cp=clip.streams.video[0]
  assert st.time_base==cp.time_base and st.time_base*512*24==1
  assert st.codec_context.extradata==cp.codec_context.extradata,(st.codec_context.extradata.hex(),cp.codec_context.extradata.hex())
  streams={s.index:dest.add_stream_from_template(s)for s in v.streams}
  patch=[p for p in clip.demux(cp)if p.dts is not None]
  assert len(patch)==37 and patch[0].is_keyframe and patch[0].dts==-1024
  j=0
  for p in v.demux():
   if p.dts is None:continue
   target=streams[p.stream.index]
   if p.stream.type=='video':
    k=p.pts//512
    if k in [FIRST,LAST]:assert p.is_keyframe
    if FIRST<=k<LAST:
     rep=patch[j];j+=1
     rep.pts+=FIRST*512;rep.dts+=FIRST*512
     assert rep.dts==p.dts
     p=rep
   p.stream=target;dest.mux(p)
  assert j==37
if __name__=='__main__':
 with check():
  create()
  splice()
 print(sha(out))
