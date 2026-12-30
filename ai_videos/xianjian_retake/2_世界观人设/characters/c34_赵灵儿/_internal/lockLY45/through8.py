from cut8 import *; new=dest;link=url;w=v8
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse,parse_qs
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1280,height=900));pg.set_default_timeout(10000)
 errs=[]
 pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.on('response',lambda r:errs.append([r.status,r.url]) if r.status>=400 else None)
 for n in map(int,sys.argv[1:]):
  src=new(n)/'audio_preview.json'
  a=read(src);pg.goto(host+link(n),wait_until='domcontentloaded')
  pg.wait_for_function("()=>document.querySelector('.sr-picture img')?.naturalWidth>0")
  au=pg.locator('audio').first
  pics=[(r['t'],r['image'])for item in a['items']for r in item['frames']]
  assert au.evaluate("a=>a.volume>0&&!a.muted")
  au.evaluate("a=>a.muted=true")
  checked=[]
  for j,(t,img) in enumerate(pics):
   end=pics[j+1][0]if j+1<len(pics) else a['duration']
   middle=(t+end)/2
   cue=next((c['text']for c in a['cues']if c['t']+.03<middle<c['end']-.03),'')
   au.evaluate("async(a,t)=>{await new Promise(r=>{a.addEventListener('seeked',r,{once:true});a.currentTime=t})}",middle)
   try:
    pg.wait_for_function("""([src,cue])=>{let el=document.querySelector('.sr-picture img');return el.complete&&el.naturalWidth>0&&new URL(el.currentSrc).searchParams.get('path')===src&&(!cue||document.querySelector('.sr-picture .sr-caption')?.textContent===cue)}""",arg=[img,cue])
   except Exception:
    print(n,j,t,img,cue,pg.locator('.sr-picture img').evaluate("x=>new URL(x.currentSrc).searchParams.get('path')"),pg.locator('.sr-picture').inner_text()[:60],errs[:2],flush=True)
    raise
   pg.locator('.sr-picture img').evaluate("el=>el.decode()")
   checked.append([j,middle,Path(img).name,cue])
  assert not errs,errs[:2]
  save(w/f'through{n}.json',dict(sha=sha(src),images=checked))
  print(n,len(checked),flush=True)
 b.close()

