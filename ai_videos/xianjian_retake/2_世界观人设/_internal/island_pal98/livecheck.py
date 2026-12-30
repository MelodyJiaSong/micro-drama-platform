from audit import *
from playwright.sync_api import sync_playwright
import sys
from urllib.parse import urlparse,parse_qs
tag,*instances=sys.argv[1:]
import os
limit=set(os.environ.get("ISLAND_CAMERAS","").split());downloads=tag.endswith("dl")
assert tag.replace('_','').isalnum() and instances
folder=root/('ui_'+tag);folder.mkdir(exist_ok=True)
def query(addr):return {k:v[0]for k,v in parse_qs(urlparse(addr).query).items()}
base='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='
reg=json.loads((drama/ar.CATALOG).read_bytes())
assets={a['id']:a for a in reg['assets']}
with sync_playwright() as rt:
 browser=rt.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page(viewport={'width':1460,'height':940})
 page.set_default_timeout(480000)
 log={};errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base+'library&kind=background',wait_until='domcontentloaded')
 page.get_by_text('仙灵岛',exact=True).first.wait_for(state='attached',timeout=600000)
 page.screenshot(path=folder/'index.jpg')
 page.on('response',lambda r:print('HTTP',r.status,r.url[:160],flush=True) if r.status>=400 or '.blend' in r.url else None)
 (folder/'index.txt').write_text(page.locator('body').inner_text(),'utf8')
 for key in instances:
  b=reg['buildings'][key]
  which=[c for c in b['cameras']if not limit or c in limit]
  if downloads:which=which[:1]
  for i,card in enumerate(which):
   e=reg['environments'][card];addr=base+e['deck']+'&id='+card+'&instance='+key
   state=e if key==e['instance']else e['variants'][key]
   row=log[key+'/'+card]=dict(url=addr,views=[],project=b['blender']['sha256'],frozen=[])
   assert state['blender']==b['blender']
   try:
    page.goto(addr,wait_until='domcontentloaded',timeout=120000)
    section=page.locator('section[aria-label="环境实例"]')
    section.wait_for(timeout=660000)
    row.update(label=section.inner_text()[:260],blend=page.locator('main a[download][href*=".blend"]').count(),link=section.locator('.er-instance').first.get_attribute('href'))
    assert row['blend']==0 and query(row['link']).get('instance')==key and query(row['link']).get('camera')==card,row
    row["detached"]=page.locator("main .pc-images,main .pc-plans,main .pc-shots,main .pc-visuals .pc-stage img").evaluate_all("arr=>arr.map(e=>e.src||e.innerText.slice(0,100))")
    assert not row["detached"],row["detached"]
    tag=key+'_'+card
    page.screenshot(path=folder/(tag+'.jpg'))
    (folder/(tag+'.txt')).write_text(page.locator('main').inner_text(),'utf8')
    for tile in section.locator('.er-tile').all():
     tile.click()
     dialog=section.locator('dialog[open]');dialog.wait_for()
     info=dialog.locator('img').first.evaluate('async e=>{await e.decode();return [e.alt,e.naturalWidth,e.naturalHeight,e.src]}')
     row['views'].append(info)
     view=state['views'][info[0]];record=assets[view['id']]
     url=query(info[-1])
     assert info[1]>=1280 and info[2]>=720,info
     assert url['path']==record['path'] and url['v']==view['sha256']==sha(Path(record['path'])),(info,view)
     row['frozen'].append(view['sha256'])
     if len(row['views'])==1 and i==0:page.screenshot(path=folder/(tag+'_zoom.jpg'))
     page.keyboard.press('Escape');dialog.wait_for(state='hidden')
    assert row['frozen']==[state['views'][v]['sha256']for v in ar.VIEWS],row
    if i==0:
     section.locator('.er-instance').first.click()
     cmd=page.locator('.place-command');cmd.wait_for()
     cmd.locator('summary').filter(has_text='显示命令').click()
     row['open']=cmd.inner_text();row['instance']=page.url
     page.screenshot(path=folder/(key+'_instance.jpg'))
     links=page.locator('main a[download][href*=".blend"]')
     row['options']=links.evaluate_all('(links)=>links.map(e=>[e.textContent,e.href])')
     if links.count()>1:links=links.filter(has_text='下载实例 Blender 工程')
     row['downloads']=links.count();row['target']=links.first.get_attribute('href') if links.count() else ''
     assert row['downloads']==1, row.get('options')
     assert key in page.url and '.blend' in row['open'],(page.url,row['open'])
     if links.count()==1:
      with page.expect_download(timeout=690000) as result:links.first.click()
      download=result.value
      row['sha']=sha(download.path());row['matches']=row['sha']==b['blender']['sha256'];download.delete();assert row['matches'],row['sha']
   except Exception as ex:
    row['error']=str(ex)[:250];page.screenshot(path=folder/(key+'_'+card+'_error.jpg'))
   print(key,card,len(row['views']),row.get('error',''),row.get('matches',''),flush=True)
   dump(folder/'test.json',dict(pages=log,errors=errors))
 browser.close()
 assert not errors and not any('error' in r for r in log.values())