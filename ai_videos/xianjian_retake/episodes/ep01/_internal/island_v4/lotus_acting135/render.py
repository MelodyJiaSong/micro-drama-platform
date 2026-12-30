from edit import *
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
   src=files[row['source']];lo,hi=row['frames'];src.seek(lo*step)
   for _ in range(lo,hi):
    buf=src.read(step);assert len(buf)==step;fw.write(buf)
 assert target.stat().st_size==total*step
arg=['-f','rawvideo','-pix_fmt','yuv420p','-video_size','1280x720','-framerate','24','-i',target]
positions=','.join('%.7f'%(r['timeline'][0]/24) for r in rows)
ff(*arg,'-c:v','libx264','-threads',8,'-colorspace','bt709','-color_range','tv','-preset','fast','-crf',12,'-force_key_frames',positions,'-g',24,'-video_track_timescale',12288,'-movflags','+faststart',u/'picture.mp4')
assert int(probe(u/'picture.mp4','-show_entries','stream=nb_frames')['streams'][0]['nb_frames'])==total
ff(*arg,'-i',u/'picture.mp4','-filter_complex','[0:v][1:v]psnr=stats_file='+str((u/'psnr.log').as_posix()),'-f','null','-')
q=[float(x.split('psnr_avg:')[1].split()[0])for x in (u/'psnr.log').read_text().splitlines()]
assert len(q)==total
write(u/'render.json',dict(timeline=sha(u/'timeline.json'),sha256=sha(u/'picture.mp4'),minPSNR=min(q),minFrame=q.index(min(q)),frames=len(q),sourcePixelLayout='yuv420p bt709 1280x720',referenceUse='preview-only'))
print('picture',len(q),min(q),q.index(min(q)),flush=True)
