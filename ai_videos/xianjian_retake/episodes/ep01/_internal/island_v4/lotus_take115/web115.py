from base115 import *
from datetime import datetime
def now():return datetime.now().isoformat()

def rawtext(path):return Path(path).read_text('utf8')
from playwright.sync_api import sync_playwright
folder=E/'previews/ep03_lotus_take115'
d=read(folder/'preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+rel(folder)+'&v='+d['editVersion']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1440,'height':946})
 p.set_default_timeout(17000)
 err=[];p.on('pageerror',lambda e:err.append(str(e)[:185]))
 p.goto(url,wait_until='domcontentloaded')
 v=p.locator('.ep-player video').first
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 p.wait_for_timeout(1500)
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 p.evaluate('''()=>{let v=document.querySelector(".ep-player video");window.l=[];for(let e of ["seeking","pause","emptied","ratechange","play","timeupdate"])v.addEventListener(e,()=>l.push([e,v.currentTime,v.src.slice(-22)]))}''')
 btn=p.get_by_role('button',name='Seedance 镜头与参考',exact=True)
 normal=p.get_by_role('button',name='完整预览',exact=True)
 dur=v.evaluate('v=>v.duration')
 assert abs(dur-d['duration'])<.1
 assert d['editVersion'] in v.evaluate('v=>v.src')
 assert p.locator('.ep-seg').count()==len(d['items'])
 v.evaluate('async v=>{v.muted=true;v.volume=.64;v.playbackRate=1.25;await v.play()}')
 p.wait_for_timeout(540)
 btn.click()
 p.wait_for_timeout(300);z=v.evaluate('v=>[v.currentTime,v.volume,v.playbackRate,v.paused]');print('switch',z,p.evaluate('l.slice(-7)'),flush=True)
 assert z[0]>.3 and z[1:]==[.64,1.25,False]
 v.evaluate('v=>v.pause()')
 seek=p.locator('.sd-select select')
 data=[]
 for g in d['seedance']['groups']:
  seek.select_option(g['id']);p.wait_for_function('id=>document.querySelector(".sd-select select")?.value===id',arg=g['id'])
  v.evaluate('v=>v.pause()')
  ps=p.locator('.sd-text p').all_text_contents()
  assert '\n'.join(ps)==rawtext(g['promptPath']),g['id']
  assert len(g['inputs'])==p.locator('.sd-files button').count()
  for j,a in enumerate(g['inputs']):
   box=p.locator('.sd-files button').nth(j);box.click()
   link=p.locator('dialog a').evaluate('e=>e.href')
   res=p.request.get(link);assert res.ok and hashlib.sha256(res.body()).hexdigest()==a['sha256'],a['name']
   data.append([g['id'],a['tag'],res.status,a['sha256']])
   p.locator('dialog header button').click()
  assert v.evaluate('v=>v.paused')
  print(g['id'],'OK',len(data),flush=True)
 shots=[]
 for idx in sorted(set([0,4,7,10,12,16,19,23,25,29,32,34,37,40,43,45,49,51,54,57,60,63,65,69,72,75,77,82,85,87,90,93,len(d['items'])-1])):
  if idx>=len(d['items']):continue
  v.evaluate("v=>{window.seek=[];v.addEventListener('seeking',()=>window.seek.push(v.currentTime),{once:true})}")
  p.locator('.ep-seg').nth(idx).click()
  v.evaluate('v=>v.pause()');p.wait_for_timeout(380);i=d['items'][idx]
  assert abs(p.evaluate('window.seek[0]')-i['t']-.05)<1/24
  text=p.locator('.ep-now-id').first.inner_text();shots.append([idx+1,text])
  if idx in [42,43,52]:p.screenshot(path=str(W/('ui-%d.jpg'%idx)),quality=81)
 t=v.evaluate('v=>v.currentTime');normal.click()
 assert v.evaluate('v=>v.paused') and abs(v.evaluate('v=>v.currentTime')-t)<.05
 p.evaluate('''()=>{const v=document.querySelector(".ep-player video");v.currentTime=v.duration-.5;v.play()}''')
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended')
 print('end',shots,err,flush=True)
 save(W/('web_%02d.json'%len(d['seedance']['groups'])),dict(sha=d['sha256'],at=now(),url=url,shots=shots,inputs=data,errors=err,playing=z,end=True))
 b.close()

