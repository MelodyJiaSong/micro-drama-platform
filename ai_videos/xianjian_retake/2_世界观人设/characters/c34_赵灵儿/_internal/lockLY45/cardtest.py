from role import *;web=stand
from playwright.sync_api import sync_playwright
import requests
link='http://127.0.0.1:8779/linger15/'
errors=[]
with sync_playwright() as rt:
 browser=rt.chromium.launch(channel='chrome',headless=True)
 pg=browser.new_page(viewport=dict(width=1420,height=980))
 pg.set_default_timeout(10000)
 pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 else None)
 def img(k,src):
  el=pg.locator('#'+k)
  el.evaluate('e=>e.decode()')
  assert el.get_attribute('src')==src and el.evaluate('e=>e.naturalWidth>=460')
 for width in (1420,390):
  pg.set_viewport_size(dict(width=width,height=930));pg.goto(link)
  pg.evaluate('Promise.all([...document.querySelectorAll("main img")].map(im=>im.decode()))')
  assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert pg.locator('main img').count()==21
  pg.screenshot(path=str(w/f'screen{width}.jpg'))
  for section,num in [('hero',2),('angles',8),('expressions',9),('views',1)]:
   items=pg.locator('#'+section+' figure button')
   assert items.count()==num
   items.first.click()
   for j in range(num):
    f=items.nth(j).locator('img').get_attribute('src')
    img('show',f)
    assert pg.locator('#link').get_attribute('href')==f
    if j==0 and section=='angles':
     pg.locator('#A04').click();img('ref','A04.png');pg.locator('#LY40').click();img('ref','LY40.png')
     pg.locator('#LY31').click();img('ref','LY31.png')
     assert pg.evaluate('document.querySelector("dialog").scrollWidth<=document.querySelector("dialog").clientWidth+1')
     pg.screenshot(path=str(w/f'pair{width}.jpg'))
     pg.locator('#full').click();assert pg.locator('.images.pair.full').count()==1;pg.locator('#full').click()
    pg.keyboard.press('ArrowRight')
   pg.keyboard.press('Escape')
  for slug in ('angles','expressions','views'):
   pg.locator('nav a[href="#'+slug+'"]').click()
   assert pg.url.endswith('#'+slug)
 browser.close()
assert not errors,errors
for f in web.iterdir():
 if f.is_file():
  r=requests.get(link+f.name,timeout=20)
  assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==sha(f),f
print('Verified all delivered bytes, 21 placements, controls, downloads, navigation, mobile width')


