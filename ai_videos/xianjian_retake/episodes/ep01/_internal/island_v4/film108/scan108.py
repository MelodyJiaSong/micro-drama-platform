from common108 import *
from reel108 import samples
from mix108 import audit_audio
from tools.shot_take import media_problem
def scan():
 for k in keys:
  meta=W/k/'video.json'
  if not meta.is_file()or (W/(k+'.scanned.json')).exists():continue
  m=read(meta);f=Path(m['file']);assert sha(f)==m['sha']
  if not(W/(k+'.jpg')).is_file():samples(k,f,speed=2 if int(k[1:])<=5 else 3,width=250,cols=5)
  levels=audit_audio(f,False)
  assert read(W/k/'receipt.json')['prompt']==rd(W/k/'prompt.txt')
  save(W/(k+'.scanned.json'),dict(video=sha(f),frames=sha(W/(k+'.jpg')),audio250ms=levels,visuallyChecked=False,asr='未做'))
  print('sampled',k,flush=True)
if __name__=='__main__':
 for t in range(180):
  scan()
  if len(list(W.glob('G*.scanned.json')))==11:break
  time.sleep(15)

