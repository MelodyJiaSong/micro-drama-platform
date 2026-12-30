from pathlib import Path
import sys,json,subprocess,numpy as np
p=Path(__file__).parent
f=json.loads((p/'film/hall.json').read_bytes())['source']['path']
n=128;m=72
a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-threads','3','-nostdin','-i',f,'-map','0:v','-an','-sn','-vf',f'scale={n}:{m}:flags=area','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-']),np.uint8).reshape(-1,m,n,3)
diff=[0]
for i in range(1,len(a)):diff.append(round(float(np.abs(a[i].astype(float)-a[i-1]).mean()),3))
(p/'film/editpoints695.json').write_text(json.dumps(diff),'utf8')
for x,y in [(5563,5601),(5777,5851),(3116,3187),(3187,4406),(4406,4542),(8251,len(a))]:
 print(x,y,sorted([(i,diff[i]) for i in range(x+1,y)],key=lambda r:-r[1])[:6])

