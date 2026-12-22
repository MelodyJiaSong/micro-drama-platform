from boards import *
from publish3 import q as d,full as name1,inn as name2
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
 for f in (ep/'previews'/name2,ep/'previews'/name1):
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
  print('movie',f.name,links.count(),flush=True)
 for f in (src01,src2):
  q=page(f);url=base+'/episode-preview?path='+rel(f)+'&audio=1'
  pg.goto(url,wait_until='domcontentloaded')
  wait('document.querySelector(".sr-picture img")?.naturalWidth>0')
  loc=pg.locator('audio').first
  out[f.name]=checkplay(loc,q,'audio')
  for chapter in q['chapters']:
   loc.evaluate('(v,t)=>{v.currentTime=t}',chapter['t']+.146)
   pg.wait_for_timeout(154)
   wait('document.querySelector(".sr-picture img")?.naturalWidth>0')
   button('模型参考')
   wait('document.querySelector(".sr-reference-grid img")?.naturalWidth>0 && Array.from(document.querySelectorAll(".sr-reference-grid img")).every(i=>i.naturalWidth>0)')
   actual=pg.locator('.sr-reference-grid img').evaluate_all('a=>a.map(x=>decodeURIComponent(x.src))')
   current=next(i for i in q['items'] if i['chapter']==chapter['id'])
   paths=[i['path']for i in current['referencePacks'][0]['images']]
   assert all(any(path in n for n in actual)for path in paths),(chapter,actual[:1],paths[:1])
   if chapter['id']=='s7':pg.screenshot(path=str(d/'ep2check.jpg'))
   button('故事板')
  if f==src01:continue
  f0=base+'/api/media?path='+rel(f/'review_inn3.zip')
  r=pg.request.get(f0,headers={'Range':'bytes=0-3'})
  assert r.ok and r.body()[:2]==b'PK'
  print('review',f.name,len(q['chapters']),r.status,flush=True)
 print('errors',errors[:3]);save(d/'browser.json',dict(checked=out,errors=errors));assert not errors
 br.close()

