from clips import *
from tools.production_checklist import ProductionChecklist
patches=[(4566,4592,'B01',3),(4646,4697,'B01',40),(5216,5246,'B05',4),(7178,7226,'B15',96),(7226,7285,'B16',27)]
blocks=[(4566,4614),(4646,4742),(5216,5264),(7178,7226),(7226,7285)]
O=E/'previews/ep01_inn053_cut'
vout=W/'ep1-trial.mp4'
def verify():
 assert sha(F)==sha(W/'ready.json')
 C.gate(E)
 for l,r,k,a in patches:
  assert sha(W/k/'original.mp4')==read(W/k/'video.json')['sha']
def create():
 verify()
 save(W/'cut-plan.json',dict(episodesource=sha(movie),frames=patches,blocks=blocks,reason='修正倚靠物辨识；保留现有同期声、客房段、字幕与原有整体节奏。仅审看，不覆盖。',inputs={k:sha(W/k/'original.mp4') for _,_,k,_ in patches}))
 ass=rel(I/'inn046/one.ass')
 for (l,r),(i,j,k,a) in zip(blocks,patches):
  assert l==i and j<=r
  crop="crop=1088:612:120:0,scale=1280:720:flags=lanczos," if k=="B16" else ""
  raw=sp.check_output(['ffmpeg','-v','error','-i',str(W/k/'original.mp4'),'-an','-vf',f'{crop}fps=24,trim=start_frame={a}:end_frame={a+j-i},setpts=PTS-STARTPTS+{i}/(24*TB),ass={ass},setpts=PTS-STARTPTS','-pix_fmt','yuv420p','-f','rawvideo','-'])
  if j<r:raw+=b''.join(im.to_ndarray(format='yuv420p').tobytes()for n,im in frames(movie,j,r))
  assert len(raw)==(r-l)*1280*1080,(l,len(raw))
  sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','24','-i','-','-an','-vf','setsar=1','-c:v','libx264','-preset','veryfast','-threads:v','10','-crf','11','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(W/f'p{l}.mp4')],input=raw,check=True)
 with ExitStack()as stack:
  src=stack.enter_context(av.open(str(movie)));s=src.streams.video[0]
  dst=stack.enter_context(av.open(str(vout),'w',options={'movflags':'+faststart'}))
  streams={t.index:dst.add_stream_from_template(t)for t in src.streams}
  by_dts={}
  for l,r in blocks:
   clip=stack.enter_context(av.open(str(W/f'p{l}.mp4')))
   cp=clip.streams.video[0];assert s.time_base==cp.time_base and cp.codec_context.extradata==s.codec_context.extradata
   for pkt in clip.demux(cp):
    if pkt.dts is None:continue
    pkt.pts+=l*512;pkt.dts+=l*512;by_dts[pkt.dts]=pkt
  for pkt in src.demux():
   if pkt.dts is None:continue
   target=streams[pkt.stream.index]
   if pkt.stream.type=='video':
    f=pkt.pts//512
    if f in [p for pair in blocks for p in pair]:assert pkt.is_keyframe
    if any(l<=f<r for l,r in blocks):pkt=by_dts.pop(pkt.dts)
   pkt.stream=target;dst.mux(pkt)
  assert not by_dts
def packets(path):
 h=hashlib.sha256();idx={}
 with av.open(str(path))as f:
  for pkt in f.demux():
   if pkt.dts is None:continue
   if pkt.stream.type=='audio':
    h.update(str((pkt.pts,pkt.duration,pkt.dts)).encode());h.update(bytes(pkt))
   else:idx[pkt.pts//512]=hashlib.sha256(bytes(pkt)).hexdigest()
 return h.hexdigest(),idx
def compare():
 audio,old=packets(movie);new,v=packets(vout)
 assert audio==new and sorted(old)==sorted(v)==list(range(8319))
 assert all(v[n]==old[n]for n in v if not any(l<=n<r for l,r in blocks))
 assert not shot_take.media_problem(vout,346.625)
 pics=[]
 for l,r,k,a in patches:
  ns=[l-3,l,l+5,(l+r)//2,r-5,r-1,r,r+9]
  for n,im in frames(vout,l-3,r+10):
   if n not in ns:continue
   f=cv2.resize(im.to_ndarray(format='bgr24'),(374,210),interpolation=3)
   cv2.putText(f,str(n),(7,19),0,.6,(50,255,255),1,cv2.LINE_AA);pics.append(f)
 cv2.imwrite(str(W/'cut.jpg'),np.vstack([np.hstack(pics[i:i+4])for i in range(0,len(pics),4)]),[1,95])
 save(W/'cutproof.json',dict(sha=sha(vout),before=sha(movie),audioPackets=audio,frameCount=len(v),pictureChanges=sum(r-l for l,r,_,_ in patches),reencoded=sum(r-l for l,r in blocks),sheet=sha(W/'cut.jpg')))
 print(read(W/'cutproof.json'))
if __name__=='__main__':create();compare()

