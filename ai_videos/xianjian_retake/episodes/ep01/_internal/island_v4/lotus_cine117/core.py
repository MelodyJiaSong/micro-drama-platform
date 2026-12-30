from pathlib import Path
import os,shutil,sys,json,hashlib,subprocess,math,zipfile,copy,csv
from PIL import Image
H=Path(__file__).resolve().parent.relative_to(Path.cwd());E=H.parents[2]
D=E.parents[1];V=E/'previews/ep03_lotus_space116';U=E/'previews/ep03_lotus_cine117'
F=U/'_internal';F.mkdir(exist_ok=True,parents=True)
read=lambda path:json.loads(path.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(f,d):
 t=f.with_suffix('.tmp');t.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n','utf8');t.replace(f)
def put(src,dst):
 dst.parent.mkdir(exist_ok=True,parents=True)
 if not dst.exists() or sha(src)!=sha(dst):shutil.copyfile(src,dst)
 return dst
track=read(H/'track.json');shots=track['shots'];ref=read(V/'preview.json');audit=read(H/'reopen.json')
assert audit['blend']==sha(H/'pilot.blend')==track['layout'] and len(shots)==30 and len(audit['states'])==30
assert audit['contact'][3][1]==0 and audit['contact'][0][1]>.10 and audit['contact'][-1][1]>.04
segments=[(r[0]['start'],r[-1]['stop'])for j in range(4)for r in [[q for q in shots if q['part']==j]]]
assert sum(b-a for a,b in segments)==track['frames']
def pp(i,geo=False):
 sub='geoB'if geo else 'recine' if any(x<=i<=y for x,y in [(84,145),(412,453),(616,680),(880,1178)])else 'cine'
 return H/sub/f'f{i:04}.png'
def ff(*args):
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def mix():
 # 48 kHz at 24 fps means exactly 2,000 samples per frame.
 src=V/'_internal/mix.m4a'
 graph=[]
 for i,(a,b) in enumerate(segments):
  n=(b-a)*2000
  fadein=3000 if i else 6000;fadeout=3000 if i<3 else 12500
  graph.append(f'[0:a]atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=t=in:ss=0:ns={fadein},afade=t=out:ss={n-fadeout}:ns={fadeout}[p{i}]')
 graph.append('[p0][p1][p2][p3]concat=n=4:v=0:a=1[mix]')
 ff('-i',src,'-filter_complex',';'.join(graph),'-map','[mix]','-c:a','aac','-b:a','256k',H/'sound.m4a')
 write(H/'sound.json',dict(source=src.as_posix(),sourceSha256=sha(src),segments=segments,frames=track['frames'],fps=24,sha256=sha(H/'sound.m4a')))
def encode():
 # Each side has the same timebase, AAC stream and GOP. Only the left render is a review master.
 timeline=H/'timeline'
 timeline.mkdir(exist_ok=True)
 for i in range(1,track['frames']+1):
  p=pp(i);target=timeline/p.name
  for name in [p,pp(i,True)]:
   assert name.stat().st_size>3000,name
   with Image.open(name)as pic:
    assert pic.size==(960,540);pic.verify()
  put(p,target)
 common=['-map','2:a','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
 ff('-framerate',24,'-i',timeline/'f%04d.png','-framerate',24,'-i',H/'geoB/f%04d.png','-i',H/'sound.m4a','-filter_complex','[0:v]split=2[main][a];[a][1:v]hstack=inputs=2[paired]','-map','[main]',*common,H/'review.mp4','-map','[paired]',*common,H/'paired.mp4')
if __name__=='__main__':
 mix()
 if 'audio'not in sys.argv:encode()
 print('Audio slices',segments,'frames',track['frames'])
