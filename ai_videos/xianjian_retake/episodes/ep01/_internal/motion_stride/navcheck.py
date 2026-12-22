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
  link=pg.locator('[role=treeitem][data-path$="/preview/board/s1-s1"][data-path^="ai_videos/xianjian_retake/"]').first
  report['nav']=link.inner_text()
  print('nav',report['nav'],flush=True);assert '开场白模' in report['nav']
  link.click();pg.wait_for_timeout(700)
  pg=b.contexts[0].pages[-1]
  wait('document.querySelector(".ep-player video")?.duration>34')
  assert 'block_stride_v4' in pg.url
  assert pg.locator('.ep-shot').count()==20
  expected=len(json.loads((w.parents[1]/'previews/block_stride_v4/preview.json').read_text('utf8'))['images'])
  assert expected==7 and pg.locator('.ep-film-images img').count()==expected
  for img in pg.locator('.ep-film-images img').all():img.scroll_into_view_if_needed()
  wait('Array.from(document.querySelectorAll(".ep-film-images img")).every(i=>i.naturalWidth>0)')
  report['photos']=expected
  pg.locator('.ep-shot').nth(16).locator('button').first.click()
  wait('document.querySelector(".ep-player video").currentTime>29')
  pg.wait_for_timeout(390);snap('nav')
  report['detail']=pg.url
  pg.goto(url+'&view=motion',wait_until='domcontentloaded')
  ready()
  report['play']=[]
  for i in [0,3,4]:
   pg.locator('.sr-motion .sr-views button').nth(i).click()
   ready()
   video().evaluate('el=>el.currentTime=1.22')
   wait('document.querySelector(".sr-motion video").currentTime>1.1 && !document.querySelector(".sr-motion video").seeking')
   assert play()>1.24
   report['play'].append(video().evaluate('el=>el.currentTime'))
   snap('test'+str(i))
  assert not [e for e in errors if not (e.startswith('404 ') and 'filming.json' in e)]

  print('OK',report,errors,flush=True)
 except Exception:
  print('ERR',pg.url,errors,pg.locator('body').inner_text()[-400:],flush=True);snap('problem');raise
 finally:
  report['errors']=errors
  (w/'web.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');b.close()

