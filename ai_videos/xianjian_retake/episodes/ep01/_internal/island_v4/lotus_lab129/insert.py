from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129'
slot=doc['items'][58]
start,end=[round(24*slot[x])for x in ('t','end')]
print(start,end,flush=True)
for x,orig,width in [('review',doc['video'],1280),('paired',doc['pairedPreview']['path'],960)]:
 dest=N/(x+'.mp4')
 dims=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',orig]).decode().strip().split(',')
 w,h=map(int,dims);width=w if x=='review' else w//2
 # Place the prop insert only over the review pane. Preserve the geometry pane and all original timing.
 graph=f"[1:v]scale={width}:{h}:force_original_aspect_ratio=increase,crop={width}:{h},setsar=1[card];[0:v][card]overlay=0:0:enable='between(n,{start},{end-1})':eof_action=repeat[v]"
 sp.run(['ffmpeg','-loglevel','error','-threads','4','-y','-i',orig,'-i',str(L/'charms-box.png'),'-i',str(L/'mix.wav'),'-filter_complex',graph,'-map','[v]','-map','2:a','-c:v','libx264','-threads','6','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)],check=True)
 print(x,w,h,sha(dest),flush=True)
data=read(L/'audio.json');data['sha']=sha(N/'review.mp4');data['insert']=[start,end,sha(L/'charms-box.png')];write(L/'audio.json',data)
p=L/'plan129.py'
if "result['items'][58]" not in p.read_text('utf8'):
 p.write_text(p.read_text('utf8').replace("result['video']=","result['items'][58]['image']=(L/'charms-box.png').as_posix()\nresult['video']="),'utf8')