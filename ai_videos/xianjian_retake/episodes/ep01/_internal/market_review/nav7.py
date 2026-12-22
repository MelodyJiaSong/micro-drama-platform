from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).resolve().parent
base='http://127.0.0.1:8766'
pre='ai_videos/xianjian_retake/episodes/ep01/previews/'
url=base+'/episode-preview?path='+pre+'ep02_market_s7_s16&audio=1'
report={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome');pg=br.new_page(viewport={'width':1450,'height':964})
 pg.set_default_timeout(16000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:154]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:140]) if r.status>=400 and 'favicon'not in r.url and not(r.status==404 and 'previews%2F'in r.url and r.url.endswith('%2Ffilming.json')) else None)
 try:
  pg.goto(url,wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".sr-picture img")?.naturalWidth>0')
  pg.wait_for_timeout(670)
  def expand(q):
   q=q.first;q.wait_for()
   for trial in range(3):
    if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
    pg.wait_for_timeout(250)
    if q.get_attribute('aria-expanded')=='true':return
   raise ValueError(q.inner_text()[:80])
  expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  meta=json.loads((w.parents[3]/'2_世界观人设/_internal/review_navigation.json').read_text('utf8'))
  for group,part in [('scenePreviews','ep03'),('scenePreviews','ep04'),('scenePreviews','ep05'),('sceneCuts','')]:
   dest='edit' if group=='sceneCuts' else 'parts/'+part
   expand(pg.locator('[role=treeitem][data-path$="/'+dest+'"][data-path^="ai_videos/xianjian_retake/"]'))
   for x in meta[group]:
    if part and x.get('part')!=part:continue
    sid=x['id'];tag=('board' if part else 'edit')+'/'+sid
    v=pg.locator('[role=treeitem][data-path$="/preview/'+tag+'"][data-path^="ai_videos/xianjian_retake/"]').first
    v.wait_for()
    report[tag]=v.inner_text()
    v.click()
    key=x['path'].split('/')[-1]
    pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key)&&Array.from(document.querySelectorAll("audio,video")).some(el=>decodeURIComponent(el.src).includes(key+"/"))',arg=key)
    print(tag,key,flush=True)
  assert not errors
  (w/'nav_horizon.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
 finally:
  print('errors',pg.url,errors[:3]);pg.screenshot(path=str(w/'nav_horizon.jpg'),type='jpeg');br.close()
