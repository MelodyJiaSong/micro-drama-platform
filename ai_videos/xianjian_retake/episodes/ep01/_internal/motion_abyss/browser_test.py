from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).parent
base='http://127.0.0.1:8766'
pre='ai_videos/xianjian_retake/episodes/ep01/previews/'
url=base+'/episode-preview?path='+pre+'abyss_review_s1&audio=1'
report={};errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome');pg=b.new_page(viewport={'width':1450,'height':964})
 pg.set_default_timeout(17000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:154]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:140]) if r.status>=400 else None)
 def wait(q):
  pg.wait_for_function('()=>'+q)
 def snap(n):
  pg.screenshot(path=str(w/(n+'.jpg')),type='jpeg',quality=78)
 def button(n):pg.get_by_role('button',name=n,exact=True).first.click()
 def ready():
  wait('document.querySelector(".sr-motion video")?.readyState>=2')
 def video():return pg.locator('.sr-motion video')
 def play():
  v=video();v.evaluate('async el=>{el.muted=true;await el.play()}')
  pg.wait_for_timeout(370)
  t=v.evaluate('el=>{el.pause();return el.currentTime}')
  assert t>0;return t
 try:
  pg.goto(url+'&view=motion',wait_until='domcontentloaded');ready()
  report['url']=pg.url
  for n,d in [('joined',34.458333),('A',19.5),('B',14.95833)]:
   if n!='joined':pg.locator('.sr-motion .sr-views button').nth(1 if n=='A' else 2).click()
   ready()
   assert abs(video().evaluate('el=>el.duration')-d)<.018
   t=play()
   assert pg.locator('.sr-stage audio').evaluate('a=>a.paused')
   report[n]=[d,t,pg.locator('.sr-motion-track button').count()]
   print(n,report[n],flush=True)
   if n=='joined':
    pg.locator('.sr-motion-track button').nth(6).click()
    wait('document.querySelector(".sr-motion video").currentTime>8.9');pg.wait_for_timeout(300);snap('web')
    assert pg.locator('.ep-film-track').count()==0
   if n=='B':
    pg.locator('.sr-motion-track button').nth(5).click()
    wait('document.querySelector(".sr-motion video").currentTime>8.35');pg.wait_for_timeout(250)
  button('故事板')
  wait('document.querySelector(".sr-picture img")?.naturalWidth>0')
  audio=pg.locator('.sr-stage audio')
  audio.evaluate('async el=>{el.muted=true;el.currentTime=11.8;await el.play()}')
  button('模型参考');wait('document.querySelector(".sr-reference-grid img")?.naturalWidth>0')
  assert audio.evaluate('el=>!el.paused&&el.currentTime>11.7')
  button('开场白模');ready()
  assert audio.evaluate('el=>el.paused')
  x=audio.evaluate('el=>el.currentTime')
  play();button('故事板');pg.wait_for_timeout(260)
  assert abs(audio.evaluate('el=>el.currentTime')-x)<.05
  report['return']=x
  ziplink=pg.locator('a[download="opening-motion.zip"]')
  assert ziplink.count()==1
  res=pg.request.get(ziplink.get_attribute('href') if ziplink.get_attribute('href').startswith('http') else base+ziplink.get_attribute('href'),headers={'Range':'bytes=0-5'},timeout=25000)
  print('zip',res.status,flush=True);report['archive']=res.status
  assert res.ok and res.body()[:2]==b'PK'
  pg.set_viewport_size({'width':403,'height':866});button('开场白模');ready();pg.wait_for_timeout(280)
  report['small']=pg.evaluate('()=>[document.documentElement.clientWidth,document.documentElement.scrollWidth]')
  snap('small')
  pg.set_viewport_size({'width':1450,'height':964})
  pg.goto(base+'/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1',wait_until='domcontentloaded')
  wait('document.querySelector(".sr-stage audio")?.duration>130')
  button('开场白模');ready()
  print('dock',pg.url,flush=True);report['dock']=True
  pg.locator('.dr-shot').nth(2).click();wait('!document.querySelector(".sr-motion video") && !document.querySelector(".sr-stage audio").paused')
  audio.evaluate('el=>el.pause()')
  def expand(q):
   q=q.first;q.wait_for()
   if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
  expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  expand(pg.locator('[role=treeitem][data-path$="/parts/ep01"][data-path^="ai_videos/xianjian_retake/"]'))
  link=pg.locator('[role=treeitem][data-path$="/preview/board/s1-s1"][data-path^="ai_videos/xianjian_retake/"]').first
  report['nav']=link.inner_text()
  print('nav',report['nav'],flush=True);assert '开场白模' in report['nav']
  link.click();pg.wait_for_timeout(700)
  pg=b.contexts[0].pages[-1]
  wait('document.querySelector(".ep-player video")?.duration>34')
  assert 'block_dream_v3' in pg.url
  assert pg.locator('.ep-shot').count()==20
  assert pg.locator('.ep-film-images img').count()==4
  pg.locator('.ep-shot').nth(16).locator('button').first.click()
  wait('document.querySelector(".ep-player video").currentTime>29')
  pg.wait_for_timeout(390);snap('nav')
  report['detail']=pg.url
  print('OK',report,errors,flush=True)
 except Exception:
  print('ERR',pg.url,errors,pg.locator('body').inner_text()[-400:],flush=True);snap('problem');raise
 finally:
  report['errors']=errors
  (w/'web.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');b.close()

