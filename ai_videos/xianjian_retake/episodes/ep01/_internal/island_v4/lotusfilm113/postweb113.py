from common113 import *
from datetime import datetime
def now():return datetime.now().isoformat()

def rawtext(path):return Path(path).read_text('utf8')
from playwright.sync_api import sync_playwright
folder=E/'previews/ep03_lotus112'
d=read(folder/'audio_preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+rel(folder)+'&audio=1&v='+d['editVersion']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1440,'height':946})
 p.set_default_timeout(17000)
 err=[];p.on('pageerror',lambda e:err.append(str(e)[:185]))
 p.goto(url,wait_until='domcontentloaded')
 v=p.locator('.sr-stage audio').first
 p.wait_for_function('()=>document.querySelector(".sr-stage audio")?.readyState>=2')
 btn=p.get_by_role('button',name='Seedance 镜头与参考',exact=True)
 normal=p.get_by_role('button',name='完整预览',exact=True)
 dur=v.evaluate('v=>v.duration')
 assert abs(dur-d['duration'])<.1
 print('audio',v.evaluate('v=>v.src'),flush=True);assert d['editVersion'] in v.evaluate('v=>v.src')
 print('segs',p.locator('.ep-seg').count(),flush=True);assert p.locator('.ep-seg').count()==len(d['items'])
 v.evaluate('async v=>{v.muted=true;v.volume=.64;v.playbackRate=1.25;await v.play()}')
 p.wait_for_timeout(540)
 btn.click()
 p.wait_for_timeout(300);z=v.evaluate('v=>[v.currentTime,v.volume,v.playbackRate,v.paused]');print('switch',z,flush=True)
 assert z[0]>.3 and z[1:]==[.64,1.25,False]
 v.evaluate('v=>v.pause()')
 seek=p.locator('.sd-select select')
 data=[]
 for g in d['seedance']['groups']:
  seek.select_option(g['id']);p.wait_for_function('id=>document.querySelector(".sd-select select")?.value===id',arg=g['id'])
  v.evaluate('v=>v.pause()')
  ps=p.locator('.sd-text p').all_text_contents()
  assert '\n'.join(ps)==rawtext(g['promptPath']),g['id']['id']
  assert len(g['inputs'])==p.locator('.sd-files button').count()
  for j,a in enumerate(g['inputs']):
   box=p.locator('.sd-files button').nth(j);box.click()
   link=p.locator('dialog a').evaluate('e=>e.href')
   res=p.request.get(link);assert res.ok and hashlib.sha256(res.body()).hexdigest()==a['sha256'],a['name']
   data.append([g['id'],a['tag'],res.status,a['sha256']])
   p.locator('dialog header button').click()
  assert v.evaluate('v=>v.paused')
  print(g['id'],'OK',len(data),flush=True)
 p.wait_for_timeout(560);pics=[]
 for ii,x in enumerate(d['items']):
  v.evaluate("(v,t)=>{v.currentTime=t;v.pause()}",x['t']+.035)
  p.wait_for_function('title=>{let im=document.querySelector(".sr-picture img");return im && im.alt===title&&im.complete&&im.naturalWidth>=640}',arg=x['title'])
  assert '第 '+str(ii+1)+' 镜' in p.locator('.sd-cursor b').inner_text()
  pics.append(x['image'])
 shots=[]
 for idx in [0,4,8,17,20,25,30,42,46,56,69,75,88,89,90,91,92,93,94,105,121,125,127,129,len(d["items"])-1]:
  if idx>=len(d['items']):continue
  v.evaluate("v=>{window.jump=[];v.addEventListener('seeking',()=>{window.jump.push(v.currentTime)},{once:true})}")
  q=p.locator('.ep-seg').nth(idx);q.scroll_into_view_if_needed();p.wait_for_timeout(400);q.click()
  v.evaluate('v=>v.pause()');p.wait_for_timeout(380);i=d['items'][idx]
  print(idx,round(i['t'],3),v.evaluate('v=>v.currentTime'),flush=True)
  got=p.evaluate('window.jump');assert got and abs(got[0]-(i['t']+.05))<1/24,(got,i['t'])
  text=p.locator('.sr-picture img').get_attribute('alt');assert text==i['title'];shots.append([idx+1,text,got[0]])
  if idx in [8,56,129,166]:p.screenshot(path=str(W/('web113-%d.jpg'%idx)),quality=81)
 t=v.evaluate('v=>v.currentTime');normal.click()
 assert v.evaluate('v=>v.paused') and abs(v.evaluate('v=>v.currentTime')-t)<.05
 p.evaluate('''()=>{const v=document.querySelector(".sr-stage audio");v.currentTime=v.duration-.5;v.play()}''')
 p.wait_for_timeout(950);assert v.evaluate('v=>v.ended || v.paused')
 print('end',shots,err,flush=True)
 save(W/'postweb.json',dict(sha=d['sha256'],at=now(),url=url,shots=shots,stills=pics,inputs=data,errors=err,playing=z,end=True))
 b.close()

