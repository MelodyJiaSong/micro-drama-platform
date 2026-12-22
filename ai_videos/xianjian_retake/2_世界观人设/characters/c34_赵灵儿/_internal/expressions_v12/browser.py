from publish import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger8/'
errors=[]
with sync_playwright()as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 for width,height in [(1440,950),(390,844)]:
  pg=b.new_page(viewport=dict(width=width,height=height))
  pg.on('response',lambda r:errors.append((r.url,r.status))if r.status>=400 else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.set_default_timeout(14000)
  pg.goto(url,wait_until='load')
  pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
  assert pg.locator('figure').count()==13
  assert pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
  pg.screenshot(path=str(work/f'layout{width}.jpg'),full_page=True)
  pg.locator('.cover').first.click()
  pg.locator('#prev').click()
  assert 'E06'in pg.locator('#title').inner_text()
  pg.locator('#close').click()
  pg.locator('#ref').click()
  for key in options:
   pg.evaluate("()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))")
   assert pg.locator('#stage img').first.get_attribute('src')=='ZL75.png'
   assert pg.locator('#stage img').last.get_attribute('src')==f'ZL75_{key}.png'
   assert pg.locator('dialog').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
   if key=='E03':pg.screenshot(path=str(work/f'compare{width}.jpg'))
   pg.locator('#next').click()
  pg.locator('#close').click()
  pg.locator('#detail').click()
  for i in (1,5):pg.locator('figure button').nth(i).click()
  pg.locator('#compare').click()
  assert pg.locator('#stage img').evaluate_all("els=>els.map(i=>i.getAttribute('src'))")==['ZL75_A02.png','ZL75_A05.png']
  pg.locator('#zoom').click()
  pg.locator('#close').click()
  pg.locator('#clear').click()
  assert pg.locator('#compare').is_disabled()
  pg.close()
 pg=b.new_page(viewport=dict(width=1840,height=1280),device_scale_factor=2)
 pg.goto(url,wait_until='load')
 pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='aside,.controls,footer,header p,figure button{display:none} header{padding:14px 0;border:0}h1{font-size:34px}main{padding:10px 26px 22px}.heading{margin-top:2px}figcaption{margin-top:4px;font-size:16px}.heading p{font-size:15px}section+section{margin-top:18px;padding-top:11px}body{background:#f5f6f2}')
 pg.locator('main').screenshot(path=str(pub/'lineup.jpg'),quality=97)
 pg.add_style_tag(content='header{display:none} main{max-width:1440px;padding:26px}section+section{border:0;margin-top:0;padding-top:0}.grid,#emotions{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}#angles figure[data-id="O"]{display:none}.heading span{font-size:0}.heading span:before{content:"赵灵儿　ZL75";font-size:18px}.heading p{display:none}.heading{margin-bottom:18px}#faceSet{display:none}')
 pg.locator('main').screenshot(path=str(pub/'angles.jpg'),quality=97)
 pg.add_style_tag(content='#angleSet{display:none}#faceSet{display:block}')
 pg.locator('main').screenshot(path=str(pub/'expressions.jpg'),quality=97)
 pg.goto(url+'?pair=O,E02')
 assert pg.locator('dialog[open] img').count()==2
 b.close()
assert not errors,errors[:3]
out.mkdir(exist_ok=True)
for name in ['ZL75.png','turn.jpg','lineup.jpg','angles.jpg','expressions.jpg','index.html','ZL75.zip']+[f.name for f in images()]:
 file=pub/name
 res=requests.get(url+name,timeout=25)
 assert res.status_code==200 and hashlib.sha256(res.content).hexdigest()==sha(file),name
 shutil.copyfile(file,out/name)
 assert sha(out/name)==sha(file)
print('desktop + mobile, compare, 12 portraits + original, ZIP and local copy passed')
