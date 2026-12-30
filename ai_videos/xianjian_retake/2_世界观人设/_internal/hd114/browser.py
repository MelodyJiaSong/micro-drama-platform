from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib
w=Path(__file__).resolve().parent
base='http://127.0.0.1:8766'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1450,'height':1024});p.set_default_timeout(30000)
 p.on('pageerror',lambda e:print('ERROR',str(e)[:120]))
 blends=set()
 for deck,card,site in [('fairy','willow','island'),('yuhang','hall','yuhang'),('yuhang','loft','yuhang'),('yuhang','hall','yuhang_after')]:
  info=p.request.get(base+'/api/environment-home?drama=xianjian_retake&card='+card).json()
  deck=info['deck']
  url=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck='+deck+'&id='+card+'&instance='+site
  p.goto(url);box=p.locator('.engine-review');box.wait_for()
  print(url,flush=True)
  pics=box.locator('.er-tile img')
  assert pics.count()==sum(x['fileState']=='ready' for x in info['projects'][site]['views'].values())==5
  for img in pics.all():
   assert 'hd114' in img.get_attribute('src')
   img.evaluate('i=>i.decode()')
   assert img.evaluate('i=>i.naturalWidth>=1280 && i.naturalHeight>=720')
  link=box.locator('a[download]').get_attribute('href')
  if site.startswith('yuhang'):blends.add(link)
  box.screenshot(path=str(w/(site+card+'.png')))
  box.locator('.er-tile').nth(3).click()
  dlg=box.locator('dialog[open]');dlg.locator('img').evaluate('i=>i.decode()')
  assert dlg.locator('img').get_attribute('alt')=='广角空间总览'
  dlg.locator('header button').click()
 assert len(blends)==1
 link=blends.pop();assert hashlib.sha256(p.request.get(base+link).body()).hexdigest() in link
 p.goto(base+'/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF')
 p.locator('.er-catalog').wait_for();print('catalog',p.locator('.er-catalog a').count())
 b.close()
