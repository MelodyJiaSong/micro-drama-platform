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
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  meta=json.loads((w.parents[3]/'2_世界观人设/_internal/review_navigation.json').read_text('utf8'))
  for group,part in [('sceneCuts','')]:
   dest='edit' if group=='sceneCuts' else 'parts/'+part
   expand(pg.locator('[role=treeitem][data-path$="/'+dest+'"][data-path^="ai_videos/xianjian_retake/"]'))
   for x in meta[group]:
    if x['id']not in ('s23-s43-v2',):continue
    sid=x['id'];tag=('board' if part else 'edit')+'/'+sid
    v=pg.locator('[role=treeitem][data-path$="/preview/'+tag+'"][data-path^="ai_videos/xianjian_retake/"]').first
    v.wait_for()
    report[tag]=v.inner_text()
    v.click()
    key=x['path'].split('/')[-1]
    pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key)&&Array.from(document.querySelectorAll("audio,video")).some(el=>decodeURIComponent(el.src).includes(key+"/"))',arg=key)
    print(tag,key,flush=True)
  pg.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  q=json.loads((w.parents[1]/"previews"/"ep03_island_full"/"preview.json").read_text("utf8"))
  player=pg.locator(".ep-player video").first
  def seek(t):
   player.evaluate("""async(v,t)=>{v.pause();v.muted=true;v.currentTime=t;await new Promise(r=>v.addEventListener('seeked',r,{once:true}));await v.play()}""",t)
   pg.wait_for_function("t=>document.querySelector('.ep-player video').currentTime>t+.33",arg=t)
   now=player.evaluate("v=>{v.pause();return v.currentTime}")
   idx=pg.locator(".ep-timeline button").evaluate_all("bs=>bs.findIndex(b=>b.getAttribute('aria-current')==='step')")
   item=q["items"][idx];assert item['t']-.4<now<item['end']+.4 and idx>=0
   print('at',round(now,2),idx,item['title'],flush=True)
  for ch in q['chapters']:seek(ch['t'])
  for t in [187.7,188.37,188.95,350,528.2,528.86,529.91,698.4]:seek(t)
  assert not errors
  (w/'nav_connected.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
 finally:
  print('errors',pg.url,errors[:3]);pg.screenshot(path=str(w/'nav_connected.jpg'),type='jpeg');br.close()
