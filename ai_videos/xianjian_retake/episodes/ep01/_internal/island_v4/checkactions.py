from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).resolve().parent
base='http://127.0.0.1:8766'
pre='ai_videos/xianjian_retake/episodes/ep01/previews/'
url=base+'/episode-preview?path='+pre+'ep03_island_cut'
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
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  meta=json.loads((w.parents[3]/'2_世界观人设/_internal/review_navigation.json').read_text('utf8'))
  for group,part in [('scenePreviews','ep03'),('scenePreviews','ep04'),('sceneCuts','')]:
   dest='edit' if group=='sceneCuts' else 'parts/'+part
   expand(pg.locator('[role=treeitem][data-path$="/'+dest+'"][data-path^="ai_videos/xianjian_retake/"]'))
   for x in meta[group]:
    if x['path'].split('/')[-1] not in ['ep03_forest_blade','first_meeting_zl75','ep04_lotus_cinema','ep03_rescue_v2']or(part and x.get('part')!=part):continue
    sid=x['id'];tag=('board' if part else 'edit')+'/'+sid
    v=pg.locator('[role=treeitem][data-path$="/preview/'+tag+'"][data-path^="ai_videos/xianjian_retake/"]').first
    v.wait_for()
    report[tag]=v.inner_text()
    v.click()
    key=x['path'].split('/')[-1]
    pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key)&&Array.from(document.querySelectorAll("audio,video")).some(el=>decodeURIComponent(el.src).includes(key+"/"))',arg=key)
    print(tag,key,flush=True)
  for g,ident,title in [('islefoes','leafimp','绿叶小妖'),('islefoes','leafspirit','绿叶妖精'),('cast','c40','罗刹鬼婆')]:
   pg.goto(base+'/drama?drama=ai_videos%2Fxianjian_retake&deck='+g+'&id='+ident,wait_until='domcontentloaded')
   pg.wait_for_function('()=>document.body.innerText.includes("如何出手、如何防守")')
   pg.wait_for_timeout(580);body=pg.locator('body').inner_text()
   print('actor',ident,body[-240:],flush=True)
   pg.screenshot(path=str(w/('actor_'+ident+'.jpg')),type='jpeg')
  assert not errors
  (w/'nav_actions.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
 finally:
  print('errors',pg.url,errors[:3]);pg.screenshot(path=str(w/'nav_actions.jpg'),type='jpeg');br.close()
