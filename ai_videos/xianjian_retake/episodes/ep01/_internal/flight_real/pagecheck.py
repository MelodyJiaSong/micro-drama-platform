from prep import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
t=z/'natural'
report={};errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome');pg=b.new_page(viewport={'width':1450,'height':930})
 pg.set_default_timeout(17000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:155]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:120]) if r.status>=400 and 'filming.json' not in r.url else None)
 def wait(test):pg.wait_for_function('()=>'+test)
 def button(name):pg.get_by_role('button',name=name,exact=True).first.click()
 for n in ['abyss_photo_review','abyss_review_s1_s6','abyss_review_s1']:
  url=base+'/episode-preview?path='+rel(ep/'previews'/n)+'&audio=1'
  pg.goto(url+'&view=motion',wait_until='domcontentloaded')
  if n=="abyss_photo_review":
   wait('document.querySelector(".sr-views")')
   if not pg.locator(".sr-motion video").count():button("开场白模")
  wait('document.querySelector(".sr-motion video")?.readyState>=2')
  assert '动作已确认'in pg.locator("body").inner_text()
  print(n,pg.locator('.sr-motion .sr-views button').all_inner_texts(),flush=True)
  report[n]=[]
  for i,d in enumerate([34.4583,19.5,14.95833,19.5,14.95833]):
   if n!='abyss_review_s1'and i not in [0,4]:continue
   pg.locator('.sr-motion .sr-views button').nth(i).click()
   wait('document.querySelector(".sr-motion video")?.readyState>=2')
   v=pg.locator('.sr-motion video')
   p=v.evaluate('v=>[v.duration,decodeURIComponent(v.currentSrc)]')
   assert abs(p[0]-d)<.025 and ('flight_real/natural/'in p[1])==(i>2),p
   if i>=3:
    button('下一帧');pg.wait_for_timeout(160);assert abs(v.evaluate('v=>v.currentTime')-1/24)<.01
   report[n].append(p)
  button('故事板');wait('document.querySelector(".sr-picture img")?.naturalWidth>0')
  assert 's1_waterfall_cut' in pg.locator('.sr-picture img').first.evaluate('i=>decodeURIComponent(i.src)')
  button('模型参考');wait('document.querySelector(".sr-reference-grid img")?.naturalWidth>0')
  wait('Array.from(document.querySelectorAll(".sr-reference-grid img")).every(i=>i.naturalWidth>0)')
  if n=='abyss_review_s1':
   assert '粗布背影' in pg.locator('body').inner_text()
   button('开场白模')
   pg.wait_for_timeout(340)
   pg.screenshot(path=str(z/'study.jpg'),type='jpeg',quality=78)
   pg.set_viewport_size({'width':404,'height':864})
   pg.wait_for_timeout(400)
   report['mobile']=pg.evaluate('()=>[document.documentElement.clientWidth,document.documentElement.scrollWidth]')
   pg.screenshot(path=str(z/'phone.jpg'),type='jpeg',quality=73)
   assert report['mobile'][1]<=report['mobile'][0]+1
   button("故事板")
   for f in ['s1-twin-preview.zip','opening-motion.zip']:
    href="/api/media?path="+rel(ep/"previews"/n/f)
    r=pg.request.get(href if href.startswith('http')else base+href,headers={'Range':'bytes=0-3'},timeout=16000)
    print(f,r.status,flush=True)
    assert r.ok
    assert r.body()[:2]==b'PK'
 print(errors)
 save(z/'ui_verified.json',dict(report=report,errors=errors))
 assert not errors
 b.close()
