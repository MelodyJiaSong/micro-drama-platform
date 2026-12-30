from pathlib import Path
import json,cv2,numpy as np,hashlib,copy,subprocess as sp
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
U=I/'inn056'
D=Path('.audit/adhoc_agents/2026-12-26/ep1s2-motion')
D.mkdir(exist_ok=True,parents=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
d=read(P/'ep01_inn071_cut/preview.json')
src=Path(d['video'])
from tools.scene_review import Scene,Episode
s=Scene('xianjian_retake','ep01','s2')
def sheet(p,ks,name,w=310,n=4):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(D/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))
p=next((E/'scenes/s2/groups/g2/renders').glob('*614cc374/generation.json'))
j=read(p)
sha=lambda f:hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
from tools.preview_handoff import check
from PIL import Image
import shutil
H=I/'hall074'
F=P/'ep01_hall074'
R=F/'_internal'
for dpath in [H,R,H/'frames']:dpath.mkdir(exist_ok=True,parents=True)
save=lambda f,x:f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups'][0]
def frame(v,k):
 c=cv2.VideoCapture(str(v));c.set(1,k);ok,x=c.read();c.release();assert ok;return x
def small(im,w=620):
 return cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
W=I/'hall075';W.mkdir(exist_ok=True)
B=Path('.audit/video_review')/read(H/'review.json')['batch']
plan=read(B/'review.json')['plan']
assert sha(F/'preview.json')==plan['source_hash'] and len(plan['rows'])==1 and plan['rows'][0]['group']=='HallAct01' and plan['rows'][0]['seconds']==9
assert sha(src)==d['sha256']
V=W/'HallAct01'
Y=W/'edit'
T=P/'ep01_hall076_cut'
L=P/'ep01_hall076_pair'
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','5',*map(str,args)],check=True)
def snap(file,t,img):
 ff('-ss',t,'-i',file,'-frames:v','1','-q:v','2',img)
def samples(file,t=0,length=9):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-ss',str(t),'-i',str(file),'-vn','-t',str(length),'-ac','1','-ar','24000','-f','f32le','-']),np.float32)
def envelope(x):
 return (10*np.log10(1e-10+np.mean(x[:len(x)//1200*1200].reshape(-1,1200)**2,axis=1))).round().astype(int)
def waves(name,x):
 z=envelope(x)
 print(name,' '.join(f'{k//20}.'+''.join('·▁▂▃▄▅▆▇█'[min(8,max(0,(int(i)+50)//5))] for i in z[k:k+20]) for k in range(0,len(z),20)))
from playwright.sync_api import sync_playwright
base="http://127.0.0.1:8766"
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 pg=b.new_page()
 pg.set_default_timeout(40000)


 j=read(L/'preview.json');q=read(T/'preview.json')
 def play(path,doc,extra='',tail=False):
  url=base+'/episode-preview?path='+path.as_posix()+'&v='+doc['sha256'][:12]+extra
  pg.set_default_timeout(75000);assert pg.goto(url,wait_until='domcontentloaded').ok
  v=pg.locator('.ep-player video').first
  v.wait_for(state="attached")
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=1")
  pg.wait_for_timeout(900)
  print(url,v.evaluate('v=>[v.currentTime,v.duration,v.error]'),flush=True)
  if path==L:
   btn=pg.locator('.sd-switch button')
   btn.last.click()
   g=j['seedance']['groups'][0]
   pg.wait_for_timeout(500)
   assert pg.locator('.sd-files button').count()==len(g['inputs'])
   assert g['shots'][0]['text'] in pg.locator('.sd-pane').text_content()
   for ref in g['inputs']:
    r=pg.request.get(base+'/api/media?path='+ref['path'])
    assert r.ok and hashlib.sha256(r.body()).hexdigest()==ref['sha256']
   v.evaluate('v=>{v.currentTime=0;v.muted=true;return v.play()}')
   pg.wait_for_timeout(1300);btn.first.click()
   pg.wait_for_timeout(500)
   if v.evaluate('v=>v.paused'):v.evaluate('v=>v.play()')
   pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  else:
   assert 136<v.evaluate("v=>v.currentTime")<137
   v.evaluate('v=>{v.currentTime=134;v.muted=true;return v.play()}')
   pg.wait_for_function("()=>document.querySelector('.ep-player video').currentTime>148")
   assert v.evaluate('v=>!v.error')
   v.evaluate('v=>{v.currentTime=v.duration-1;return v.play()}')
   pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  print(v.evaluate("v=>[v.ended,v.error]"),flush=True)
 play(T,q,'&scene=s2&shot=st3')
 play(L,j)
 b.close()

