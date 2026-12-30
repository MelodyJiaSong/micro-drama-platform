from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn056_cut/preview.json')
src=Path(d['video'])
master=I/'inn056/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn070_bg'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups']
from tools import video_review as vr
from tools.preview_handoff import check
A=F/'audio_preview.json'
U=I/'inn056';V=I/'inn067'
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'

from playwright.sync_api import sync_playwright
ep=Episode('xianjian_retake','ep01')
batch,record=ep.current()
assert batch==read(W/'link.json')['batch']
base='http://127.0.0.1:8766'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page()
 p.goto(base+'/video-review/'+batch)
 print(p.url,p.locator('#queue .stats').last.inner_text(),flush=True)
 assert p.locator('form button[type=submit]').count()==1
 links=p.locator('#queue article li a').evaluate_all("els=>els.filter(e=>!e.closest('details')?.parentElement?.closest('#queue>details')).map(e=>e.href)")
 expected=[f['sha256'] for g in record['plan']['rows'] for f in g['inputs']]
 print(len(links),len(expected),flush=True)
 links=p.locator('#queue article li a').evaluate_all('els=>els.map(e=>e.href)')[-len(expected):]
 assert len(links)==len(expected)==17
 for link,digest in zip(links,expected):
  res=p.request.get(link);assert res.ok and hashlib.sha256(res.body()).hexdigest()==digest
 print('17 hashes ok',flush=True)
 p.goto(base+'/video-review/scenes/xianjian_retake/ep01/s3#XJ-EP01-S3-05')
 assert '070' in p.locator('body').inner_text()
 print('S3 ok',p.locator('a[href*=inn070]').count())
 b.close()
