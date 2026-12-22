from publish import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger5/'
errs=[]
with sync_playwright()as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 for wid,height in [(1440,980),(390,844)]:
  pg=b.new_page(viewport=dict(width=wid,height=height))
  pg.set_default_timeout(20000)
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.on('response',lambda x:errs.append([x.status,x.url])if x.status>=400 else None)
  pg.goto(url,wait_until='load',timeout=60000)
  assert pg.locator('article:visible').count()==10
  pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
  for idx in range(5):
   pg.locator('#modes button').nth(idx).click()
   assert pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
   if idx in [0,1,2,3]:pg.screenshot(path=str(work/f'grid{idx}_{wid}.jpg'),full_page=True)
  pg.locator('#modes button').first.click()
  pg.locator('.frame:visible').first.click()
  pg.locator('#next').click()
  assert 'ZL52'in pg.locator('#caption').inner_text()
  pg.locator('#close').click()
  for j in [1,7]:pg.locator('article:visible figcaption button').nth(j).click()
  pg.locator('#compare').click()
  pg.evaluate("()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))")
  assert pg.locator('#stage img').count()==2
  for idx in range(5):
   pg.locator('#expressions button').nth(idx).click()
   assert pg.locator('#stage .tile').count()==2
   assert pg.locator('dialog').evaluate("(d)=>d.scrollWidth<=d.clientWidth+2")
   if idx==0: pg.screenshot(path=str(work/f'pair{wid}.jpg'))
  pg.locator('#close').click()
  pg.locator('#clear').click()

  for j,k in enumerate([43,45,48,60],1):
   pg.locator('#scenes button').nth(j).click()
   assert pg.locator('article:visible').count()==4
   assert pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
   if k!=60:
    for h in range(3):
     pg.locator('article:visible .comparebase').nth(h).click()
     pg.evaluate("()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))")
     assert pg.locator('#stage img').nth(0).get_attribute('src')==f'base{k}.png'
     assert pg.locator('#stage img').nth(1).get_attribute('src')==f'ZL{51+(j-1)*3+h}.png'
     assert pg.locator('dialog').evaluate("(d)=>d.scrollWidth<=d.clientWidth+2")
     if j==1 and h==0:pg.screenshot(path=str(work/f'twins{wid}.jpg'))
     pg.locator('#close').click()
   else:
    pg.screenshot(path=str(work/f'mixed{wid}.jpg'),full_page=True)
    assert pg.locator('article:visible img').last.get_attribute('src')=='ZL60.png'
  pg.locator('#scenes button').first.click()
  assert pg.locator('article:visible').count()==10
  pg.close()
 pg=b.new_page(viewport=dict(width=1640,height=1160),device_scale_factor=1.6)
 pg.goto(url,wait_until='load')
 pg.locator('#modes button').nth(4).click()
 pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='header aside,.bar,footer,#scenes,figcaption button,.comparebase{display:none} .four #wall{grid-template-columns:repeat(5,1fr);margin-top:18px}main{padding:0 2% 24px}h1{font-size:32px}header{padding-top:20px;padding-bottom:12px} .desc{font-size:14px;color:#334d4d}header p{display:none}')
 pg.locator('main').screenshot(path=str(pub/'lineup.jpg'),quality=96)
 pg.locator('#modes button').first.evaluate("b=>b.click()")
 pg.locator('main').screenshot(path=str(pub/'faces.jpg'),quality=97)
 pg.close()
 pg=b.new_page()
 for k in [43,45,48,60]:
  pg.goto(url+f'?base={k}')
  assert pg.locator('article:visible').count()==4
 pg.goto(url+'?pair=51,57')
 assert pg.locator('dialog[open] #stage img').count()==2
 pg.close()
 b.close()
assert not errs,errs[:3]
for name in ['faces.jpg','lineup.jpg','base43.png','base45.png','base48.png','costume.png']:
 assert (pub/name).stat().st_size>90000
 assert hashlib.sha256(requests.get(url+name,timeout=12).content).hexdigest()==sha(pub/name)
for name,checksum in json.loads((work/'hashes.json').read_text(encoding='utf8')).items():
 assert hashlib.sha256(requests.get(url+name,timeout=12).content).hexdigest()==checksum
assert hashlib.sha256(requests.get(url+'linger.zip',timeout=30).content).hexdigest()==sha(pub/'linger.zip')
print('desktop + mobile, 5 modes, compare, 10 full images and ZIP verified')
