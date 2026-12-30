from common114 import *
from tools.preview_handoff import check
def film(folder,base,data):
 tag=data['editVersion']
 target=folder/(base+'_'+tag+'.mp4')
 manifest=W/(base+tag+'.ffconcat');lines=['ffconcat version 1.0'];items=data['items']
 # Use one pixel layout and raster throughout a concat stream to preserve frame durations.
 def uniform(img):
  if base=='map':return Path(img)
  f=Q/'video_ingest'/(sha(img)+'.png');assert f.exists()
  return f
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
  sub=W/(base+'.srt')
  def tm(t):
   n=round(t*1000);return f'00:{n//60000:02d}:{(n//1000)%60:02d},{n%1000:03d}'
  sub.write_text(''.join(f"{j+1}\n{tm(c['t'])} --> {tm(c['end'])}\n{c['text']}\n\n"for j,c in enumerate(data['cues'])),encoding='utf8')
  fonts=R/'.audit'/'half114_fonts'
  fonts.mkdir(parents=True,exist_ok=True)
  if not (fonts/'msyh.ttc').exists():
   shutil.copyfile(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyh.ttc',fonts/'msyh.ttc')
  vf="fps=24,setsar=1,format=yuv420p,subtitles="+rel(sub)+":fontsdir=.audit/half114_fonts:force_style='FontName=Microsoft YaHei,FontSize=17,MarginV=16,Outline=1.2,Shadow=0.5,Alignment=2'"

  sp.run(['ffmpeg','-nostdin','-v','error','-filter_threads','3','-y','-f','concat','-safe','0','-i',manifest,'-i',data['audio'],'-map','0:v','-map','1:a','-vf',vf,'-fps_mode','cfr','-r','24','-t','%.8f'%data['duration'],'-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-g','72','-tune','stillimage','-c:a','copy','-movflags','+faststart',tmp],check=True)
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
  b=t.submit(film,E/'previews/ep03_route114','map')
  a.result();b.result()
