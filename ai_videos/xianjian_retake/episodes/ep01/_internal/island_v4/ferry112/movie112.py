from common112 import *
from tools.preview_handoff import check
def film(folder,base):
 data=read(folder/'audio_preview.json')
 tag=data['editVersion']
 target=folder/(base+'_'+tag+'.mp4')
 manifest=W/(base+tag+'.ffconcat');lines=['ffconcat version 1.0'];items=data['items']
 # Use one pixel layout and raster throughout a concat stream to preserve frame durations.
 import cv2
 normalized=W/'video_ingest';normalized.mkdir(exist_ok=True)
 def uniform(img):
  if base=='map':return Path(img)
  dest=normalized/(sha(img)+'.png')
  if not dest.is_file():
   raw=cv2.imread(img)
   if raw.shape[:2]!=(720,1280):raw=cv2.resize(raw,(1280,720),interpolation=cv2.INTER_LANCZOS4)
   assert cv2.imwrite(str(dest),raw,[cv2.IMWRITE_PNG_COMPRESSION,1])
  return dest
 for z in items:
  lines.extend(["file '"+uniform(z['image']).resolve().as_posix()+"'",'option framerate 24','duration %.8f'%(z['end']-z['t'])])
 lines.extend([lines[-3],lines[-2]])
 manifest.write_text('\n'.join(lines)+'\n',encoding='utf8')
 if not target.exists() and (folder/'preview.json').exists():
  prior=read(folder/'preview.json')
  def visual(z):return [(x['t'],x['end'],sha(x['image']))for x in z['items']]
  if prior['editVersion']!=tag and sha(prior['video'])==prior['sha256'] and data['sha256']==sha(out/'_internal'/prior['editVersion']/'story.m4a') and visual(data)==visual(prior):
   shutil.copyfile(prior['video'],target)
 if not target.exists():
  tmp=target.with_suffix('.part.mp4')
  sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',manifest,'-i',data['audio'],'-map','0:v','-map','1:a','-vf','fps=24,setsar=1,format=yuv420p','-fps_mode','cfr','-r','24','-t','%.8f'%data['duration'],'-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-g','72','-tune','stillimage','-c:a','copy','-movflags','+faststart',tmp],check=True)
  tmp.replace(target)
 data.update(video=rel(target),sha256=sha(target))
 data['seedance']['cutSha256']=data['sha256']
 for key in ('audio','kind'):data.pop(key)
 print(check(data),flush=True)
 save(folder/'preview.json',data)
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ThreadPoolExecutor(2)as t:
  a=t.submit(film,out,'lotus')
  b=t.submit(film,E/'previews/ep03_route112','map')
  a.result();b.result()
