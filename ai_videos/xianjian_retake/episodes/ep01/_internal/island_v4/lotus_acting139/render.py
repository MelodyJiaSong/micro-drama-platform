from edit import *
from petal import apply_petal
from contextlib import ExitStack
import shutil
a=read(u/'timeline.json');assert a['rows']==rows
cache=u/'working';cache.mkdir(exist_ok=True)
step=1280*720*3//2
with ExitStack()as stack:
 files={}
 for path,signature in a['sourceSHA256'].items():
  assert sha(path)==signature
  tgt=cache/(signature[:20]+'.yuv')
  if not tgt.exists():
   filt='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' if path.endswith('.mkv')else 'format=yuv420p'
   temp=tgt.with_suffix('.partial')
   ff('-i',path,'-map','0:v:0','-vf',filt,'-threads',3,'-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo',temp)
   temp.rename(tgt)
  assert tgt.stat().st_size%step==0
  files[path]=stack.enter_context(tgt.open('rb'))
  print(Path(path).parent.name,tgt.stat().st_size//step,flush=True)
 target=cache/'timeline.yuv'
 with target.open('wb') as fw:
  for row in rows:
   assert fw.tell()==step*row['timeline'][0]
   for seg in [row]+row.get('inserts',[]):
    src=files[seg['source']];lo,hi=seg['frames']
    cuts=[lo]+sorted(set(x for a,b,_ in row.get('grade',[])for x in [a,b]if lo<x<hi))+[hi]
    if seg.get('treatment'):cuts=[lo,hi]
    for st,en in zip(cuts,cuts[1:]):
     filt=next((f for a,b,f in row.get('grade',[]) if a<=st<en<=b),'')
     filt=seg.get('treatment',filt)
     if filt:
      if 'crop='in filt:filt+=',scale=1280:720:flags=lanczos,setsar=1'
      if row['prior']==18:
       src.seek(st*step)
       payload=b''.join(apply_petal(src.read(step),18,j)for j in range(st,en))
       coded=sp.check_output(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-video_size','1280x720','-framerate','24','-i','-','-frames:v',str(en-st),'-vf',filt,'-threads','3','-pix_fmt','yuv420p','-f','rawvideo','-'],input=payload)
      else:
       coded=ff('-ss','%.9f'%(st/24),'-f','rawvideo','-pix_fmt','yuv420p','-video_size','1280x720','-framerate','24','-i',src.name,'-frames:v',en-st,'-vf',filt,'-threads',3,'-pix_fmt','yuv420p','-f','rawvideo','-')
      assert len(coded)==step*(en-st)
      fw.write(coded)
     else:
      src.seek(st*step)
      for _ in range(st,en):
       buf=src.read(step);assert len(buf)==step;fw.write(apply_petal(buf,row['prior'],_))
   assert fw.tell()==step*row['timeline'][1]
 assert target.stat().st_size==total*step
arg=['-f','rawvideo','-pix_fmt','yuv420p','-video_size','1280x720','-framerate','24','-i',target]
positions=','.join('%.7f'%(r['timeline'][0]/24) for r in rows)
ff(*arg,'-c:v','libx264','-threads',8,'-colorspace','bt709','-color_range','tv','-preset','veryfast','-crf',11,'-force_key_frames',positions,'-g',24,'-video_track_timescale',12288,'-movflags','+faststart',u/'picture.mp4')
assert int(probe(u/'picture.mp4','-show_entries','stream=nb_frames')['streams'][0]['nb_frames'])==total
ff(*arg,'-i',u/'picture.mp4','-filter_complex','[0:v][1:v]psnr=stats_file='+str((u/'psnr.log').as_posix()),'-f','null','-')
q=[float(x.split('psnr_avg:')[1].split()[0])for x in (u/'psnr.log').read_text().splitlines()]
assert len(q)==total
write(u/'render.json',dict(timeline=sha(u/'timeline.json'),sha256=sha(u/'picture.mp4'),minPSNR=min(q),minFrame=q.index(min(q)),frames=len(q),sourcePixelLayout='yuv420p bt709 1280x720',referenceUse='preview-only'))
print('picture',len(q),min(q),q.index(min(q)),flush=True)
