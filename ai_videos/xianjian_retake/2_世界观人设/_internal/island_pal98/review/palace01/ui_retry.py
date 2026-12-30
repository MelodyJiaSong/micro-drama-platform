from playwright.sync_api import sync_playwright
import json,sys,hashlib
from pathlib import Path
base=Path(sys.argv[1])
with sync_playwright()as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1280,'height':900},accept_downloads=True)
 page.set_default_timeout(180000)
 page.on('requestfailed',lambda req:print('failed',req.url,req.failure,flush=True) if '/api/environment-home' in req.url else None)
 page.on('response',lambda res:print('status',res.url,res.status,flush=True) if '/api/environment-home' in res.url else None)
 def inspect(url):
  res=page.goto(url,wait_until='domcontentloaded',timeout=300000)
  print(res.status,url,flush=True)
 from urllib.parse import urlparse,parse_qs,unquote
 for instance,worker in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
  data=json.loads((base/'kits'/(instance+'_palace.json')).read_bytes())
  log=(base/'review'/worker/'ui_retry.txt').open('w',encoding='utf8')
  def say(*a):print(*a,file=log,flush=True);print(*a,flush=True)
  for name,row in data['cameras'].items():
   try:
    inspect(row['url'])
    page.wait_for_selector('button.er-tile',timeout=800000)
    tiles=page.locator('button.er-tile')
    say(name,page.url,tiles.count(),page.locator('a.er-instance').first.get_attribute('href'))
    for i in range(tiles.count()):
     tile=tiles.nth(i)
     title=tile.inner_text().splitlines()[0]
     tile.click(timeout=80000)
     big=page.locator('dialog.er-zoom[open] img').first
     big.wait_for(state='visible',timeout=85000)
     big.evaluate('async i=>await i.decode()')
     src=big.get_attribute('src')
     path=parse_qs(urlparse(src).query).get('path',[''])[0]
     match=[k for k,v in row['views'].items() if v['path']==path]
     say(title,match,unquote(src)[-110:],big.evaluate('i=>[i.naturalWidth,i.naturalHeight,Math.round(i.getBoundingClientRect().width)]'),tile.locator('img').evaluate('i=>Math.round(i.getBoundingClientRect().width)'))
     page.locator('dialog.er-zoom[open] button').filter(has_text='关闭').first.click(timeout=60000)
   except Exception as ex:
    say('UI error',str(ex)[:300],page.locator('body').inner_text()[-800:])
   if name=='palace':
    try:
     link=page.locator('a.er-instance').first
     if not link.count():link=page.locator('a[href*="space=shuiyue&instance="]').first
     link.click(timeout=160000)
     a=page.locator('a[download="'+instance+'.blend"]').first
     a.wait_for(timeout=500000)
     say('实例页面',page.url,a.inner_text(),a.get_attribute('href'))
     with page.expect_download(timeout=160000) as dl:a.click(timeout=15000)
     dest=dl.value.path()
     digest=hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()
     say('下载',dl.value.suggested_filename,dest.stat().st_size,digest,digest==data['project']['sha256'])
     dl.value.delete()
    except Exception as ex:say('download error',str(ex)[:400],page.locator('body').inner_text()[-620:])
  log.close()
 browser.close()