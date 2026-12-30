from make import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger12/'
errs=[]
with sync_playwright()as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1370,height=950));pg.set_default_timeout(10000)
 pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.on('response',lambda r:errs.append([r.status,r.url])if r.status>=400 else None)
 def img(k,idx):
  v=pg.locator('#'+k)
  v.evaluate('el=>el.decode()')
  assert v.get_attribute('src')==name(idx)+'.png'and v.evaluate('el=>el.naturalWidth')==1024
 for width in [1370,390]:
  pg.set_viewport_size(dict(width=width,height=920))
  pg.goto(url);pg.wait_for_function('()=>[...document.querySelectorAll("main img")].every(i=>i.complete&&i.naturalWidth>0)')
  assert pg.locator('.grid button').count()==10
  img('original',21)
  assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for j in range(10):
   pg.locator('.grid button').nth(j).click()
   img('current',j+31)
   assert pg.locator('#single').get_attribute('href')==name(j+31)+'.png'
  pg.locator('#pin').click();img('original',40);img('current',31)
  pg.locator('#anchor').select_option('5');img('original',36)
  pg.locator('#swap').hover();pg.mouse.down();img('current',36);pg.mouse.up();img('current',31)
  pg.locator('#full').click();assert pg.locator('.viewer.full').count()==1;pg.locator('#full').click()
  pg.locator('#current').click();pg.keyboard.press('ArrowRight');img('show',32);pg.keyboard.press('Escape')
  pg.reload();img('original',36);img('current',32)
  pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(w/f'page{width}.jpg'),full_page=width>400)
 b.close()
assert not errs,errs
for f in web.iterdir():
 if f.is_file():
  r=requests.get(url+f.name,timeout=10);assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==sha(f),f
print('10 photos, side-by-side comparison, pin, source, direct link, hold, keyboard, downloads, mobile width OK')
