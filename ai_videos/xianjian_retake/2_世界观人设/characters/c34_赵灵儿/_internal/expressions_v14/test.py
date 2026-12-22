from make import *
from playwright.sync_api import sync_playwright
import requests
def test():
 url='http://127.0.0.1:8779/linger10/'
 errs=[]
 with sync_playwright()as rt:
  b=rt.chromium.launch(channel='chrome',headless=True)
  pg=b.new_page(viewport=dict(width=1380,height=980));pg.set_default_timeout(12000)
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.on('response',lambda r:errs.append([r.status,r.url])if r.status>=400 else None)
  pg.goto(url);pg.wait_for_function('()=>[...document.querySelectorAll("main img")].every(i=>i.complete&&i.naturalWidth>0)')
  assert pg.locator('.grid button').count()==10
  for j in range(10):
   pg.locator('.grid button').nth(j).click()
   pg.locator('#current').evaluate('el=>el.decode()')
   assert pg.locator('#current').get_attribute('src')==f'LY{j+11:02}.png'
   assert pg.locator('#single').get_attribute('href')==f'LY{j+11:02}.png'
   assert pg.locator('#current').evaluate('el=>el.naturalWidth')>480
  pg.locator('.grid button').first.click()
  pg.locator('#swap').hover();pg.mouse.down();assert pg.locator('#current').get_attribute('src')=='source.png';pg.mouse.up();pg.wait_for_function('()=>document.querySelector("#current").getAttribute("src")==="LY11.png"')
  pg.locator('#full').click();assert pg.locator('.viewer.full').count()==1;pg.locator('#full').click()
  pg.screenshot(path=str(w/'desk.jpg'),full_page=True)
  pg.locator('#current').click();pg.keyboard.press('ArrowRight')
  assert pg.locator('#show').get_attribute('src')=='LY12.png'
  pg.keyboard.press('Escape')
  pg.set_viewport_size(dict(width=390,height=844));pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(w/'phone.jpg'))
  assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  b.close()
 assert not errs,errs
 for f in web.iterdir():
  if f.is_file():
   r=requests.get(url+f.name);assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==sha(f),f
 print('10 photos + downloads and source, keyboard, mobile OK')
if __name__=='__main__':test()

