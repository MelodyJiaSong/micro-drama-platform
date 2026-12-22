from asset import *
from playwright.sync_api import sync_playwright
import requests
fail=[]
with sync_playwright()as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 pg=br.new_page(viewport=dict(width=1400,height=970));pg.set_default_timeout(90000)
 pg.on('pageerror',lambda e:fail.append(str(e)))
 pg.on('response',lambda r:fail.append([r.status,r.url])if r.status>=400 else None)
 pg.goto(home,wait_until='domcontentloaded');pg.locator('.pc-studies').wait_for()
 print(pg.locator('.pc-studies').inner_text()[:170],flush=True)
 assert 'ZL75' in pg.locator('.pc-studies').inner_text()
 tabs=pg.locator('.pc-studies button[aria-pressed]');photos=[]
 for i in range(tabs.count()):
  tabs.nth(i).click()
  pg.wait_for_function('()=>[...document.querySelectorAll(".pc-study-grid img")].length>0&&[...document.querySelectorAll(".pc-study-grid img")].every(i=>i.complete&&i.naturalWidth>0)')
  pics=pg.locator('.pc-study-grid img').evaluate_all('els=>els.map(x=>new URL(x.currentSrc).searchParams.get("path"))')
  assert not any('lock60' in q or 'ZL60' in q for q in pics)
  photos+=pics;print(i,len(pics),flush=True)
 print('videos',pg.locator('video').evaluate_all('els=>els.map(x=>x.src)')[:1],flush=True)
 def play(v):
  v.scroll_into_view_if_needed()
  vals=v.evaluate("""async x=>{x.muted=true;await x.play();await new Promise(r=>setTimeout(r,410));x.pause();let t=x.currentTime;x.currentTime=6.5;await new Promise(r=>x.addEventListener('seeked',r,{once:true}));return [x.duration,t,x.videoWidth,x.videoHeight,x.currentTime]}""")
  print(vals,flush=True);assert vals[1]>.15 and vals[2:4]==[720,1280]
 if pg.locator('video').count():play(pg.locator('video').first)
 pg.goto('http://127.0.0.1:8779/#c34',wait_until='domcontentloaded')
 item=pg.locator('#c34');assert 'ZL75'in item.inner_text()
 play(item.locator('video'))
 item.screenshot(path=str(w/'article.jpg'))
 br.close()
for url,f in [(media(video),video),('http://127.0.0.1:8779/linger8/ZL75.mp4',video),(media(sheet),sheet),(media(src),src)]:
 r=requests.get(url);assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==sha(f)
print('errors',fail[:3]);assert not fail
save(w/'webcard.json',dict(photos=photos,video=sha(video),sheet=sha(sheet),time=ts()))

