"""Extract actual frames from an existing approved edit. Never alter the source file or generate footage."""
from pathlib import Path
import sys,hashlib,subprocess,json
from fractions import Fraction
R=Path(__file__).parent
title,key,positions=sys.argv[1:4]; frs=[int(a)for a in positions.split(',')];assert len(frs)==16 and sorted(set(frs))==frs
media=R.parents[2]/'episodes/ep01/previews'/title
meta=json.loads((media/'preview.json').read_bytes())
f=Path(meta['video']);board=R/'film'/f'{key}.jpg';board.parent.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb')as q:return hashlib.file_digest(q,'sha256').hexdigest()
def ref(p):return dict(path=p.resolve().relative_to(Path.cwd()).as_posix(),sha256=sha(p))
source=ref(f);assert source['sha256']==meta['sha256']
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',str(f)]))['streams'][0]
rate=Fraction(probe['r_frame_rate']);assert rate==24 and frs[-1]<int(probe['nb_frames'])
if not board.exists():subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','3','-i',str(f),'-map','0:v','-an','-sn','-vf',r"select='"+'+'.join(f"eq(n,{i})"for i in frs)+"',scale=480:270:flags=lanczos,tile=4x4",'-frames:v','1','-q:v','2','-n',str(board)],check=True)
# Decode the selected source frames independently and compare their small thumbnails to the board.
import numpy as np
def decode(p,flt):return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-i',str(p),'-map','0:v','-an','-sn','-vf',flt,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']),np.uint8)
small=decode(board,'scale=128:72:flags=area').reshape(4,18,4,32,3).transpose(0,2,1,3,4).reshape(16,18,32,3)
src=decode(f,"select='"+'+'.join(f"eq(n,{i})"for i in frs)+"',scale=32:18:flags=area").reshape(16,18,32,3)
matches=[dict(tile=i+1,frame=v,sec=round(float(v/rate),4),mae=round(float(np.abs(small[i].astype(float)-src[i]).mean()),3))for i,v in enumerate(frs)]
assert max(q['mae']for q in matches)<8
report=dict(image=ref(board),source=source,probe=probe,matches=matches)
board.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
print(source['sha256'][:12],len(matches),max(q['mae']for q in matches))

