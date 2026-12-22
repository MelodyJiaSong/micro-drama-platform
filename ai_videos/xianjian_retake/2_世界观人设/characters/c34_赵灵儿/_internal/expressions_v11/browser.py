from publish import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger7/'
errors=[]
with sync_playwright()as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 for width,height in [(1440,950),(390,844)]:
  pg=b.new_page(viewport=dict(width=width,height=height))
  pg.on('response',lambda r: errors.append((r.url,r.status)) if r.status>=400 else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.set_default_timeout(14000)
  pg.goto(url,wait_until='load')
  pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
  def check():
   assert pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
  for i in [1,2,0]:
   pg.locator('#filter button').nth(i).click()
   check()
   assert pg.locator('figure:visible').count()==(5 if i else 10)
  pg.screenshot(path=str(work/f'layout{width}.jpg'),full_page=True)
  pg.locator('.cover').first.click()
  pg.locator('#prev').click()
  assert 'ZL80'in pg.locator('#title').inner_text()
  pg.locator('#close').click()
  pg.locator('#zoom').click()
  check()
  for j in range(5):
   pg.locator('.twins').nth(j).click()
   assert pg.locator('#viewer img').evaluate_all("els=>els.map(i=>i.getAttribute('src'))")==[f'ZL{71+j}.png',f'ZL{76+j}.png']
   assert pg.locator('dialog').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
   pg.locator('#toggle').click()
   pg.locator('#toggle').click()
   pg.locator('#close').click()
  pg.locator('.vs').first.click()
  for i in range(71,81):
   pg.evaluate("()=>Promise.all([...document.querySelectorAll('#viewer img')].map(i=>i.decode()))")
   assert pg.locator('#viewer img').first.get_attribute('src')=='base.png'
   assert pg.locator('#viewer img').last.get_attribute('src')==f'ZL{i}.png'
   assert pg.locator('dialog').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
   if i==71:pg.screenshot(path=str(work/f'compare{width}.jpg'))
   pg.locator('#next').click()
  pg.locator('#close').click()
  for i in (1,7):pg.locator('.pick').nth(i).click()
  pg.locator('#compare').click()
  assert pg.locator('#viewer img').evaluate_all("els=>els.map(i=>i.getAttribute('src'))")==['ZL72.png','ZL78.png']
  pg.locator('#close').click()
  pg.locator('#clear').click()
  assert pg.locator('#compare').is_disabled()
  pg.close()
 pg=b.new_page(viewport=dict(width=1760,height=1280),device_scale_factor=1.6)
 pg.goto(url,wait_until='load')
 pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='aside,.toolbar,footer,header p{display:none} header{padding:12px 0 8px;border:0}h1{font-size:32px}main{padding:10px 26px 22px}.note{display:inline;margin-left:12px;font-size:15px}.cover{aspect-ratio:auto}.cover img{width:100%;height:auto}#grid{row-gap:15px}figcaption{margin-top:6px}')
 pg.locator('main').screenshot(path=str(pub/'lineup.jpg'),quality=97)
 pg.evaluate("()=>zoom(true)")
 pg.locator('main').screenshot(path=str(pub/'details.jpg'),quality=97)
 pg.goto(url+'?pair=60,75')
 assert pg.locator('dialog[open] img').count()==2
 b.close()
assert not errors,errors[:3]
out.mkdir(exist_ok=True)
for name in ['base.png','ZL60.png','lineup.jpg','details.jpg','index.html','linger.zip']+[f.name for f in images()]:
 file=pub/name
 res=requests.get(url+name,timeout=20)
 assert res.status_code==200 and hashlib.sha256(res.content).hexdigest()==sha(file),name
 shutil.copyfile(file,out/name)
 assert sha(out/name)==sha(file)
print('desktop + mobile, compare with ZL60, ten originals, ZIP and local copy passed')
