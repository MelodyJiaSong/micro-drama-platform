from shore import *
from playwright.sync_api import sync_playwright
q=rd(screen/'preview.json')
p=R/q['video']
assert q['sha256']==rd(F/'verify.json')['sha']==sha(p)
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page();page.set_default_timeout(20000)
 page.goto(p.as_uri(),wait_until='domcontentloaded')
 page.wait_for_function('()=>document.querySelector("video")?.readyState>=2')
 v=page.locator('video').first
 v.evaluate('v=>{v.muted=true;v.pause()}')
 for k in range(0,len(q['items']),40):
  starts=[x['t']+.05 for x in q['items'][k:k+40]]
  got=v.evaluate('''async(v,ts)=>{let ok=0;for(let t of ts){let jump=new Promise(r=>v.addEventListener("seeked",r,{once:true}));v.currentTime=t;await Promise.race([jump,new Promise(r=>setTimeout(r,1800))]);if(v.readyState<2||v.seeking||Math.abs(v.currentTime-t)>.1)throw Error(t);ok++}return ok}''',starts)
  print('local seek',k+got,flush=True)
  assert len(starts)==got
 browser.close()
save(F/'local.json',dict(sha=q['sha256'],seeked=len(q['items'])))

