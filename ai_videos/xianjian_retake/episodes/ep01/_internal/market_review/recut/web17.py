from touch17 import *
d=out
def directory(k):return ep/'previews'/('ep02_river_soft' if k==2 else 'ep02_market_mix')
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
out={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':950})
 pg.set_default_timeout(15000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:164]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:145])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 def wait(s):pg.wait_for_function('()=>'+s)
 def button(n):pg.get_by_role('button',name=n,exact=True).first.click()
 def checkplay(loc,q,key):
  data=loc.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<25&&v.currentTime<0.22;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
  assert data[1]>.1 and abs(q['duration']-data[0])<.06 and q[key] in data[2] and data[-1]>0,data
  return data
 for f in (directory(int(c)) for c in ['2']):
  q=read(f/'preview.json');url=base+'/episode-preview?path='+rel(f)
  pg.goto(url,wait_until='domcontentloaded')
  wait('document.querySelector(".ep-player video")?.readyState>=2')
  v=pg.locator('.ep-player video').first
  out[f.name]=checkplay(v,q,'video');links=pg.locator('.ep-player .ep-timeline button')
  assert links.count()==len(q['items'])
  for pos,i in enumerate(q['items']):
   links.nth(pos).click()
   pg.wait_for_function('(i)=>document.querySelectorAll(".ep-player .ep-timeline button")[i]?.getAttribute("aria-current")==="step" && !document.querySelector(".ep-player video").seeking',arg=pos)
   now=v.evaluate('v=>{v.pause();return v.currentTime}')
   assert abs(now-i['t'])<.46,(pos,i,now)
  assert len(q['chapters'])==9 and len(q['items'])==57
  for mark in [18.31,43.34,69.87,149.1,168.28,216.84, q['chapters'][-1]['t']-.37,q['duration']-1.27]:
   v.evaluate('''async (v,t)=>{v.pause();v.currentTime=t;await new Promise(r=>v.addEventListener("seeked",r,{once:true}));await v.play()}''',mark)
   pg.wait_for_function('t=>document.querySelector(".ep-player video").currentTime>t+.63',arg=mark)
   v.evaluate('v=>v.pause()')
  print('cross-links',pg.locator('.ep-links a').evaluate_all('links=>links.map(a=>a.getAttribute("href"))'),flush=True)
  pg.screenshot(path=str(d/'player.jpg'),type='jpeg')
  print('movie',f.name,links.count(),flush=True)
 print('errors',errors[:3]);save(d/('browser'+'15'+'.json'),dict(checked=out,errors=errors));assert not errors
 br.close()
