from pathlib import Path
import json, subprocess as sp,re,os
from PIL import Image
w=Path(__file__).resolve().parent
os.chdir(w.parents[6])
j=json.loads((w.parents[2]/'previews/ep04_arc_v8/audio_preview.json').read_text('utf8'))
def tc(t):
 a=round(t*1000)
 return f'00:{a//60000:02}:{a//1000%60:02},{a%1000:03}'
s=[]
for c in j['cues']:
 text=c['text'].split('　')[-1]
 chunks=[]
 for z in re.findall('[^。，？！、…]+[。，？！、…]*',text):
  if chunks and not chunks[-1].endswith(('。','！','？')) and len(chunks[-1]+z)<=15:chunks[-1]+=z
  else:chunks.append(z)
 t=c['t']
 for z in chunks:
  end=t+len(z)/len(text)*(c['end']-c['t'])
  s.append(f"{len(s)+1}\n{tc(t)} --> {tc(end)}\n{z.rstrip('。，')}\n\n");t=end
(w/'dialog.srt').write_text(''.join(s),'utf8')
fs=[f for i in j['items'] for f in i['frames']]
lines=[]
for k,f in enumerate(fs):
 a=round(f['t']*24); b=round((fs+[{'t':j['duration']}])[k+1]['t']*24)
 if b<=a: continue
 fn=f'frame{k:03}.png'
 Image.open(f['image']).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(w/fn,compress_level=1)
 lines+= [f"file '{fn}'","option framerate 24",f"duration {(b-a)/24:.8f}"]
(w/'timeline.txt').write_text('\n'.join(lines+lines[-3:-1]),'utf8')
audio=Path(j['audio']).resolve()
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','timeline.txt','-i',str(audio),'-vf',"fps=24,subtitles=dialog.srt:original_size=1280x720:force_style='Fontname=Microsoft YaHei,Fontsize=27,Outline=1.4,Shadow=0,MarginV=69',fade=in:d=0.3,fade=out:st=251.12:d=0.4",'-t',str(j['duration']),'-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','copy','-movflags','+faststart','promise09.mp4'],cwd=w,check=True)

