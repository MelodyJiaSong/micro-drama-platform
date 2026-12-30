"""Identify timestamps of the review stills in the selected cut using decoded video only."""
import sys,json,hashlib,subprocess,numpy as np
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent
ep=R.parents[2]/'episodes/ep01'
file=ep/'previews/ep01_hall098_cut/_internal/da78a8d6b57f/trial.mp4'
sheet=ep/'_internal/input_completion/film689.jpg'
def ref(n):
 with n.open('rb') as src:h=hashlib.file_digest(src,'sha256').hexdigest()
 return dict(path=n.relative_to(Path.cwd()).as_posix(),sha256=h)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',str(file)]))['streams'][0]
assert probe['r_frame_rate']=='24/1'
raw=np.asarray(Image.open(sheet).convert('RGB'))
images=raw.reshape(4,234,4,416,3).transpose(0,2,1,3,4).reshape(16,234,416,3)
tile=images.reshape(16,18,13,32,13,3).mean(axis=(2,4))
p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','4','-i',str(file),'-map','0:v:0','-an','-sn','-vf','scale=32:18:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,check=True)
frames=np.frombuffer(p.stdout,dtype=np.uint8).reshape(-1,18,32,3)
assert frames.shape[0]==int(probe['nb_frames'])
matches=[]
for n,still in enumerate(tile):
 error=np.mean(np.abs(frames-still.astype('float32')),axis=(1,2,3))
 i=int(error.argmin());matches.append(dict(tile=n+1,frame=i,sec=round(i/24,4),mae=round(float(error[i]),3)))
print('MATCH',[(q['frame'],q['mae'])for q in matches])
print('times',[q['sec']for q in matches])
results=dict(source=ref(file),image=ref(sheet),probe=probe,matches=matches)
(R/sys.argv[1]/'film_reference.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
