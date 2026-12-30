from core import *
import requests
spans=[(146,261),(454,531),(893,990)]
p=H/'short';p.mkdir(exist_ok=True)
gr=[];frame=1
for j,(a,b) in enumerate(spans):
 for fr in range(a,b+1):
  for k in (0,1):
   q=pp(fr,k);dest=p/f'{k}f{frame:04}.png'
   if not dest.exists():os.link(q,dest)
  frame+=1
 gr.append(f'[2:a]atrim=start_sample={(a-1)*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=t=in:ns=2800,afade=t=out:ss={(b-a+1)*2000-3400}:ns=3400[a{j}]')
gr.extend(['[a0][a1][a2]concat=n=3:v=0:a=1[a]','[0:v][1:v]hstack=inputs=2[v]'])
dest=U/'three-cuts.mp4'
ff('-framerate',24,'-i',p/'0f%04d.png','-framerate',24,'-i',p/'1f%04d.png','-i',H/'sound.m4a','-filter_complex',';'.join(gr),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-threads','6','-pix_fmt','yuv420p','-crf',15,'-movflags','+faststart','-c:a','aac','-b:a','224k',dest)
r=requests.get('http://127.0.0.1:8766/api/media',params={'path':dest.as_posix()},timeout=20)
assert r.content==dest.read_bytes()
print(r.status_code,len(r.content),(frame-1)/24)
