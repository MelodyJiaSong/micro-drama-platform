"""核对楼层导航。候选模式只给测试进程注入实测楼层数据，保留真实状态和所有签核字段。"""
from catalog698 import *
from playwright.sync_api import sync_playwright
stage='--staged'in sys.argv
v=sys.argv[1];key='yuhang_after'if '--after' in sys.argv else 'yuhang'
out=root/'.audit/inn698web';out.mkdir(exist_ok=True)
site='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=yuhang&instance='+key+'&camera=hall'
with sync_playwright() as play:
 browser=play.chromium.launch(headless=True,channel="chrome")
 tab=browser.new_page(viewport={'width':1560,'height':1035},device_scale_factor=1)
 tab.set_default_timeout(190000)
 failures=[]
 tab.on('download',lambda x:failures.append('download'))
 tab.on('pageerror',lambda x:failures.append(str(x)))
 if stage:
  def handle(route):
   res=route.fetch(timeout=200000);doc=res.json()
   state=next(s for home in doc["sites"]if home['id']=='yuhang' for s in home['instances'] if s['id']==key)
   floors=[read(R/v/(key+'_'+a+'_maptest.json'))for a in ('hall','loft')]
   for item in floors:
    for needle in item['pins']: needle['title']=reg['environments'][needle['card']]['title']
   state.update(floorMaps=floors)
   route.fulfill(response=res,json=doc)
  tab.route("**/api/environment-tree?*xianjian_retake*",handle)
 tab.goto(site,wait_until="domcontentloaded")
 panel=tab.get_by_role("region",name="整栋空间导航")
 panel.wait_for()
 for small in (False,True):
  for level,links in [('一楼',7),('二楼',4)]:
   tab.set_viewport_size({'width':393,'height':852} if small else {'width':1560,'height':1035})
   panel.get_by_role("button",name=level,exact=True).click()
   image=panel.locator('.inn-base img')
   assert image.evaluate("async e=>{await e.decode();return e.naturalWidth==1824}")
   pins=panel.locator(':scope > .inn-map .inn-pin')
   assert pins.count()==links
   assert panel.locator(':scope > .inn-map a.inn-pin').count()==(links if key=='yuhang' else 1)
   assert all('instance='+key in node.get_attribute('href') for node in panel.locator(':scope > .inn-map a.inn-pin').all())
   boxes=[q.bounding_box() for q in pins.all()]
   assert all(x['x']+x['width']<y['x'] or y['x']+y['width']<x['x'] or x['y']+x['height']<y['y'] or y['y']+y['height']<x['y'] for i,x in enumerate(boxes) for y in boxes[i+1:]),boxes
   panel.scroll_into_view_if_needed()
   tag=key+'_'+('draft' if stage else 'floor')+str(links)+('_mobile' if small else '')
   def verify_layer():
    wanted='hall' if links==7 else 'loft'
    assert panel.get_by_role('button',name=level,exact=True).get_attribute('aria-pressed')=='true',tag
    assert panel.locator('header button[aria-pressed=true]').count()>=1
    assert pins.count()==links,(tag,'房间数量变化',pins.count())
    assert wanted+'_floor.jpg' in image.get_attribute('src'),(tag,image.get_attribute('src'))
    assert 'camera='+wanted in panel.locator('footer a').get_attribute('href')
    assert panel.locator('.inn-index > *').count()==links
    assert panel.locator('dialog header strong').inner_text().startswith(level)
    assert image.evaluate("async e=>{await e.decode();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))));return e.isConnected && e.currentSrc===e.src && e.naturalWidth===1824}")
   verify_layer()
   panel.screenshot(path=str(out/(tag+'.jpg')),quality=91,animations='disabled')
   verify_layer()
   panel.locator(".inn-base").click();preview=panel.locator('dialog[open]');preview.wait_for()
   assert preview.locator('img').evaluate("async e=>{await e.decode();return e.naturalWidth==1824}")
   tab.keyboard.press("Escape")
   preview.wait_for(state='hidden')
   verify_layer()
   panel.get_by_role("button",name="隐藏标记").click()
   assert not pins.count()
   panel.get_by_role("button",name="显示标记").click()
   print(tag,len(boxes),'pins, large view passed',flush=True)
 if not stage:
  panel.locator('footer a').click()
  tab.locator('.place-command option:checked').first.wait_for(state='attached')
  assert tab.locator('.place-command code').inner_text().endswith("'loft' floor")
 assert not failures,failures
 if stage:tab.unroute_all(behavior="wait")
 browser.close()

