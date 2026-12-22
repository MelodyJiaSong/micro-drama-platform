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
  pg.goto(base+'/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1',wait_until='domcontentloaded')
  wait('document.querySelector(".sr-picture img")?.naturalWidth>0')
  pg.locator('.dr-shot').nth(2).wait_for();pg.wait_for_timeout(650)
  def expand(q):
   q=q.first;q.wait_for()
   for trial in range(3):
    if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
    pg.wait_for_timeout(250)
    if q.get_attribute('aria-expanded')=='true':return
   raise ValueError(q.inner_text()[:80])
  expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  expand(pg.locator('[role=treeitem][data-path$="/parts/ep01"][data-path^="ai_videos/xianjian_retake/"]'))
  expand(pg.locator('[role=treeitem][data-path$="/parts/ep02"][data-path^="ai_videos/xianjian_retake/"]'))
  expand(pg.locator('[role=treeitem][data-path$="/edit"][data-path^="ai_videos/xianjian_retake/"]'))
  for part in ['board/s1-s6','board/s7-s16','edit/s1','edit/s2','edit/s1-s6']:
   v=pg.locator('[role=treeitem][data-path$="/preview/'+part+'"][data-path^="ai_videos/xianjian_retake/"]').first
   v.wait_for()
   report[part]=v.inner_text()
   print(part,v.inner_text(),flush=True)
  v.click()
  pg.wait_for_timeout(1070)
  pg=b.contexts[0].pages[-1]
  print(pg.url)
  assert 'ep01_midnight_cut'in pg.url
  wait('document.querySelector(".ep-player video")?.duration>60')
  assert pg.locator('.ep-player .ep-timeline button').count()>100
  print('success')
 finally:
  print('errors',errors[:3]);(w/'nav_summary.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
  b.close()

