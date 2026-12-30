from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn056')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn055_cut/preview.json')
src=Path(d['video'])
master=I/'inn054/mix.wav'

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
F=P/'ep01_inn056_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)
old=read(P/'ep01_inn053/preview.json')['seedance']
from playwright.sync_api import sync_playwright
from tools import video_review as vr
base='http://127.0.0.1:8766'
home=base+'/video-review/episodes/xianjian_retake/ep01'
e=Episode('xianjian_retake','ep01')
batch,record=e.current()
assert not (vr.QUEUE/batch/'clicked.json').exists()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page()
 p.goto(home+'#queue')
 print(p.locator('#queue .stats').inner_text())
 print(p.locator('#queue footer').inner_text())
 print(p.locator('#queue .shot h2').all_text_contents())
 assert p.locator('form button[type=submit]').count()==1 and p.locator('form button[type=submit]').is_enabled()
 assert p.locator('#queue article').count()==6
 assert p.locator('#queue .shot img').count()==6
 links=p.locator('#queue article li a').evaluate_all('a=>a.map(el=>el.href)')
 expected=[f['sha256'] for g in record['plan']['rows'] for f in g['inputs']]
 assert len(links)==len(expected)==42
 for u,h in zip(links,expected):
  res=p.request.get(u)
  assert res.ok and hashlib.sha256(res.body()).hexdigest()==h
  res.dispose()
 print('42 HTTP hash OK')
 for g in record['plan']['rows']:
  assert g['prompt'] in p.locator('#queue').text_content()
 print(p.locator('header .watch a').evaluate_all('a=>a.map(el=>el.href)'))
 p.set_viewport_size(dict(width=390,height=844))
 print('overflow',p.evaluate('document.body.scrollWidth-innerWidth'))
 for n in [2,3]:
  p.goto(base+'/video-review/scenes/xianjian_retake/ep01/s'+str(n))
  print(p.locator('.round').first.inner_text())
  assert '056' in p.locator('.round').first.inner_text()
  assert p.locator('.case').count()*4==p.locator('.diagnosis h4').count()
  for j in range(1,4):
   card=p.locator(f'#XJ-EP01-S{n}-0{j}')
   assert '待重出' in card.inner_text()
   card.locator('.subject').click()
   assert card.locator('pre').count()>=2
  for u in p.locator('.round').first.locator('.watch a').evaluate_all('a=>a.map(el=>el.href)'):
   z=b.new_page();z.goto(u)
   v=z.locator('.ep-player audio,.ep-player video').first
   z.wait_for_function('v=>v.readyState>=2',arg=v.element_handle(),timeout=16000)
   z.wait_for_timeout(650);t=v.evaluate('v=>v.currentTime')
   v.evaluate('async v=>{await v.play()}')
   z.wait_for_timeout(390)
   print(n,t,v.evaluate('v=>v.currentTime'),u.split('/')[-1])
   assert v.evaluate('v=>v.currentTime')>t
   z.close()
 b.close()
assert not (vr.QUEUE/batch/'clicked.json').exists()
print('no submit',batch)
