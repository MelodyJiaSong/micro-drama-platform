from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).resolve().parent
base='http://localhost:8766'
pre='ai_videos/xianjian_retake/episodes/ep01/previews/'
url=base+'/episode-preview?path='+pre+'ep03_rescue_v2'
report={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome');pg=br.new_page(viewport={'width':1450,'height':964})
 pg.set_default_timeout(16000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:154]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:140]) if r.status>=400 and 'favicon'not in r.url and not(r.status==404 and 'previews%2F'in r.url and r.url.endswith('%2Ffilming.json')) else None)
 try:
  pg.goto(url,wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  pg.wait_for_timeout(670)
  def expand(q):
   q=q.first;q.wait_for()
   for trial in range(3):
    if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
    pg.wait_for_timeout(250)
    if q.get_attribute('aria-expanded')=='true':return
   raise ValueError(q.inner_text()[:80])
  expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
  def directory(t):
   expand(pg.locator('[role=treeitem][data-path$="/'+t+'"][data-path^="ai_videos/xianjian_retake/"]'))
  directory('research')
  directory('source-reels')
  from urllib.parse import quote
  directory('source-reels/'+quote('仙灵岛 · 探路'))
  row=pg.locator('[role=treeitem][data-path$="/preview/source/g95"]').first
  row.wait_for()
  print('source',row.inner_text(),flush=True)
  row.click()
  key='ep03_spring_game'
  pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key)&&Array.from(document.querySelectorAll("audio,video")).some(el=>decodeURIComponent(el.src).includes(key+"/"))',arg=key)
  pg.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  for label,k in [('看改编 · 泉边初遇','first_meeting_zl75'),('实机素材 · 追雷与雷咒','ep03_spring_game'),('看完整连剪','ep03_island_full'),('实机素材 · 追雷与雷咒','ep03_spring_game')]:
   pg.get_by_role('link',name=label,exact=True).first.click()
   pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key)&&Array.from(document.querySelectorAll("audio,video")).some(el=>decodeURIComponent(el.src).includes(key+"/")&&el.readyState>=2)',arg=k)
   print(k,flush=True)
  assert not errors,errors
 finally:
  print('errors',pg.url,errors[:3]);pg.screenshot(path=str(w/'thunder_nav.jpg'),type='jpeg');br.close()
