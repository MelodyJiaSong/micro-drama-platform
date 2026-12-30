from make import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger14/'
errs=[]
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 pg=br.new_page()
 pg.set_default_timeout(12000)
 pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.on('response',lambda r:errs.append([r.status,r.url])if r.status>=400 else None)
 def ready():
  pg.evaluate('Promise.all([...document.querySelectorAll("main img")].map(im=>im.decode()))')
  pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
  assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert pg.evaluate('Math.abs(document.querySelector("#left").clientHeight-document.querySelector("#large").clientHeight)<2')
 for width in (1330,390):
  pg.set_viewport_size(dict(width=width,height=915))
  pg.goto(url);ready()
  assert pg.locator('#tiles button').count()==10
  pg.screenshot(path=str(w/f'view{width}.jpg'),full_page=True)
  pg.locator('.route button').first.click()
  for i in range(10):
   pg.locator('#tiles button').nth(i).click()
   ready()
   assert pg.locator('#one').get_attribute('href')==key(41+i)+'.png'
   assert pg.locator('#large img').count()==3
   assert all(el.get_attribute('src')==key(41+i)+'.png' for el in pg.locator('#large img').all())
  pg.locator('#pin').click();ready()
  assert pg.locator('#left img').get_attribute('src')=='LY50.png'
  for n in (1,2,3):
   pg.locator('.route button').nth(n).click();ready()
   assert pg.locator('#large img').count()==1
   assert pg.locator('#left img').get_attribute('style')==pg.locator('#large img').get_attribute('style')
  for ref in ['A01','A04','A05','source']:
   pg.locator('#base').select_option(ref);ready()
   assert pg.locator('#left img').get_attribute('src')==ref+'.png'
  pg.locator('#large').click()
  pg.keyboard.press('ArrowRight')
  assert pg.locator('#zoom').get_attribute('src')=='LY42.png'
  pg.keyboard.press('Escape')
  pg.goto(url+'#LY45-1-source');pg.reload();ready()
  assert pg.locator('#number').inner_text()=='LY45'
 br.close()
assert not errs,errs
for f in web.iterdir():
 if f.is_file():
  r=requests.get(url+f.name,timeout=15)
  assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==sha(f),f
print('All files verified over HTTP, 10 sets, original and 3 prior views, single and triple shots, mobile width, side by side, deep links OK')
