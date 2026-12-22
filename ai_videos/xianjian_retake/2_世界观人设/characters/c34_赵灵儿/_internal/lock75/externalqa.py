from publish import *
from playwright.sync_api import sync_playwright
from urllib.parse import parse_qs,urlsplit
import requests
errs=[]
def check_card(pg):
 pg.goto(host+'/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34',wait_until='domcontentloaded')
 try:pg.locator('.pc-studies').wait_for(timeout=13000)
 except Exception:print(pg.locator('body').inner_text()[-500:]);raise
 detail=pg.locator('.pc-studies')
 print(detail.inner_text()[:120],flush=True)
 assert 'ZL60'in detail.inner_text()
 for i in range(4):
  pg.locator('.pc-studies button[aria-pressed]').nth(i).click()
  pg.wait_for_function('()=>[...document.querySelectorAll(".pc-study-grid img")].length>0&&[...document.querySelectorAll(".pc-study-grid img")].every(i=>i.complete&&i.naturalWidth>0)')
  if i in [0,2]:detail.screenshot(path=str(w/f'card{i}.jpg'))
 print('card pass',flush=True)
def extras(pg):
 for mf,indices in read(w/'other.json').items():
  m=read(mf);pg.goto(host+'/episode-preview?path='+Path(mf).parent.as_posix()+'&audio=1',wait_until='domcontentloaded')
  pg.wait_for_function("()=>document.querySelector('.sr-picture img')?.naturalWidth>0")
  au=pg.locator('audio').first
  pics=[(r['t'],r['image'])for item in m['items']for r in item['frames']]
  checked=0
  for j,(t,img)in enumerate(pics):
   if '/lock75/'not in img:continue
   end=pics[j+1][0]if j+1<len(pics)else m['duration']
   au.evaluate("async(a,t)=>{await new Promise(r=>{a.addEventListener('seeked',r,{once:true});a.currentTime=t})}",(t+end)/2)
   pg.wait_for_function("""src=>{let el=document.querySelector('.sr-picture img');return el.complete&&el.naturalWidth>0&&new URL(el.currentSrc).searchParams.get('path')===src}""",arg=img)
   checked+=1
  assert checked==len(indices)
  print('preview',Path(mf).parent.name,checked,flush=True)
def cast(pg):
 pg.goto('http://127.0.0.1:8779/#c34')
 pg.locator('#c34').scroll_into_view_if_needed()
 assert 'ZL60'in pg.locator('#c34').inner_text()
 pg.wait_for_function('()=>[...document.querySelectorAll("#c34 img")].every(i=>i.complete&&i.naturalWidth>0)')
 assert pg.locator('#c34 img').count()==2
 for u in pg.locator('#c34 img').evaluate_all('(imgs)=>imgs.map(i=>i.src)'):
  assert hashlib.sha256(requests.get(u,timeout=10).content).hexdigest()in [sha(sheet),sha(src)]
 pg.locator('#c34').screenshot(path=str(w/'gallery.jpg'))
 print('cast ok',flush=True)
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1440,height=960));pg.set_default_timeout(45000)
 pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.on('response',lambda r:errs.append([r.status,r.url]) if r.status>=400 else None)
 for task in sys.argv[1:]:{'card':check_card,'extras':extras,'cast':cast}[task](pg)
 b.close()
assert not errs,errs[:3]


