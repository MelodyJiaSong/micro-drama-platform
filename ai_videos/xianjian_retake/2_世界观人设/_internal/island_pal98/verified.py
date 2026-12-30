from audit import *
from playwright.sync_api import sync_playwright
folder=root/'ui_verified';folder.mkdir(exist_ok=True)
base='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='
reg=json.loads((drama/ar.CATALOG).read_bytes())
assets={a['id']:a for a in reg['assets']}
with sync_playwright() as rt:
 browser=rt.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page(viewport={'width':1460,'height':940})
 page.set_default_timeout(120000)
 log={};errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base+'library&kind=background',wait_until='domcontentloaded')
 page.get_by_text('仙灵岛',exact=True).first.wait_for(state='attached',timeout=210000)
 page.screenshot(path=folder/'index.jpg')
 page.on('response',lambda r:print('HTTP',r.status,r.url[:160],flush=True) if r.status>=400 or '.blend' in r.url else None)
 (folder/'index.txt').write_text(page.locator('body').inner_text(),'utf8')
 for key in ['lotus','shuiyue','shuiyue_after','island','maze','mercy','tomb']:
  b=reg['buildings'][key]
  for i,card in enumerate(b['cameras']):
   e=reg['environments'][card];addr=base+e['deck']+'&id='+card+'&instance='+key
   row=log[key+'/'+card]=dict(url=addr,views=[])
   try:
    page.goto(addr,wait_until='domcontentloaded',timeout=120000)
    section=page.locator('section[aria-label="环境实例"]')
    section.wait_for(timeout=180000)
    row.update(label=section.inner_text()[:260],blend=page.locator('main a[download][href*=".blend"]').count(),link=section.locator('.er-instance').first.get_attribute('href'))
    tag=key+'_'+card
    page.screenshot(path=folder/(tag+'.jpg'))
    (folder/(tag+'.txt')).write_text(page.locator('main').inner_text(),'utf8')
    for tile in section.locator('.er-tile').all():
     tile.click()
     dialog=section.locator('dialog[open]');dialog.wait_for()
     info=dialog.locator('img').first.evaluate('async e=>{await e.decode();return [e.alt,e.naturalWidth,e.naturalHeight,e.src]}')
     row['views'].append(info)
     if len(row['views'])==1 and i==0:page.screenshot(path=folder/(tag+'_zoom.jpg'))
     page.keyboard.press('Escape');dialog.wait_for(state='hidden')
    if i==0:
     section.locator('.er-instance').first.click()
     cmd=page.locator('.place-command');cmd.wait_for()
     row['open']=cmd.inner_text();row['instance']=page.url
     page.screenshot(path=folder/(key+'_instance.jpg'))
     links=page.locator('main a[download][href*=".blend"]')
     row['downloads']=links.count();row['target']=links.first.get_attribute('href') if links.count() else ''
     if links.count()==1:
      with page.expect_download(timeout=180000) as result:links.first.click()
      download=result.value
      row['sha']=sha(download.path());row['matches']=row['sha']==b['blender']['sha256'];download.delete()
   except Exception as ex:
    row['error']=str(ex)[:250];page.screenshot(path=folder/(key+'_'+card+'_error.jpg'))
   print(key,card,len(row['views']),row.get('error',''),row.get('matches',''),flush=True)
   dump(folder/'test.json',dict(pages=log,errors=errors))
 browser.close()