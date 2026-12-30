from pathlib import Path
import os,sys,json,numpy as np,subprocess,hashlib
H=Path(__file__).resolve().parent.relative_to(Path.cwd());old=H.parent/'lotus_seed119'
E=H.parents[2];V=E/'previews/ep03_lotus_space116'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(H/'both').mkdir(exist_ok=True)
trims=[(0,1579),(1752,4011),(4055,4943)]
n=0
for a,b in trims:
 for k in range(a+1,b+1):
  n+=1;p=H/'both'/f'f{n:04}.png'
  if not p.exists():os.link(old/'both'/f'f{k:04}.png',p)
assert n==4726
def edit(src):
 buf=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ar','48000','-ac','2','-f','f32le','-'])
 x=np.frombuffer(buf,'<f4').reshape(-1,2)
 y=np.concatenate([x[a*2000:b*2000]for a,b in trims])
 # Continue the outgoing ambience under the incoming shot for 260 ms. Avoid any tail of the removed speech.
 for first,at in [(1579,1579),(4011,3838)]:
  l=12480;i=at*2000;u=np.linspace(0,1,l)[:,None]
  y[i:i+l]=np.cos(u*np.pi*.5)*x[first*2000:first*2000+l]+np.sin(u*np.pi*.5)*y[i:i+l]
 assert len(y)==4726*2000
 dst=H/'mix.m4a'
 subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','aac','-b:a','256k',str(dst)],input=y.tobytes(),check=True)
 (H/'sound.json').write_text(json.dumps(dict(source=src.as_posix(),sourceSha256=sha(src),sha256=sha(dst),segments=trims,fps=24,frames=n,crossfadeMs=260),indent=1),'utf8')
 return dst
src=edit(V/'_internal/mix.m4a')
(H/'dialogue.ass').write_text((old/'dialogue.ass').read_text('utf8').split('Dialogue: 0,0:01:09')[0],'utf8')
folder=H
common=['-map','1:a','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(src),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0,ass='+H.as_posix()+'/dialogue.ass,split[main][c];[b]crop=960:540:960:0[geo];[c][geo]hstack=inputs=2[pair]','-map','[main]',*common,str(folder/'review.mp4'),'-map','[pair]',*common,str(folder/'paired.mp4')],check=True)
