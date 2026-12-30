from pathlib import Path
import os,shutil,sys,json,hashlib,subprocess,math,zipfile,copy,csv
from PIL import Image
H=Path(__file__).resolve().parent.relative_to(Path.cwd());E=H.parents[2]
D=E.parents[1];V=E/'previews/ep03_lotus_space116';U=E/'previews/ep03_lotus_seed119'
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
assert audit['blend']==sha(H/'full.blend')==track['layout'] and len(shots)==95 and len(audit['states'])==95
assert audit['contact'][3][1]==0 and audit['contact'][0][1]>.10 and audit['contact'][-1][1]>.04
segments=[(r[0]['start'],r[-1]['stop'])for j in range(1)for r in [[q for q in shots if q['part']==j]]]
assert sum(b-a for a,b in segments)==track['frames']
def pp(i,geo=False):
 return H/('geoB' if geo else 'cine')/f'f{i:04}.png'
def encode():
 src=V/'_internal/mix.m4a'
 write(H/'sound.json',dict(source=src.as_posix(),sourceSha256=sha(src),segments=segments,frames=track['frames'],fps=24,sha256=sha(src)))
 common=['-map','1:a','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(src),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0[main]','-map','[main]',*common,str(H/'review.mp4'),'-map','[b]',*common,str(H/'paired.mp4')],check=True)
def stills():
 import cv2,numpy as np
 for d in ['cine','geoB']:(H/d).mkdir(exist_ok=True)
 proof=[]
 for r in shots:
  for f in {r['a'],r['b'],r['mid']}| (set(range(3566,3575)) if r['n']==71 else set()):
   a=cv2.imread(str(H/'both'/f'f{f:04}.png'))
   for i in range(2):assert cv2.imwrite(str(pp(f,i)),a[:,960*i:960*(i+1)],[cv2.IMWRITE_PNG_COMPRESSION,1])
   if f==r['mid']and r['n'] in (6,29,30,31,33,34,66,88):
    proof.append(cv2.resize(a,(1280,360),interpolation=cv2.INTER_AREA))
 assert cv2.imwrite(str(U/'comparison.jpg'),np.concatenate(proof))
def remux(src,ad,dest):
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(src),'-i',str(ad),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(dest)],check=True)
if __name__=='__main__':
 if 'stills' not in sys.argv:encode()
 if 'encode' not in sys.argv:stills()
