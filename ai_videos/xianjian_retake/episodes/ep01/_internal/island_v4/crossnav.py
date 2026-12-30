from crosspublish import *
from playwright.sync_api import sync_playwright
base='http://localhost:8766'
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':920});pg.set_default_timeout(24000)
 errors=[];results=[]
 pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:147])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 try:
  pg.goto(base+url(two),wait_until='domcontentloaded')
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
  for n in (1,3,2):
   q=rd(paths[n-1]/'preview.json')
   s=f'第 {n} 集 · '+labels[n-1]+' · 正片'
   row=pg.locator('[role=treeitem]').filter(has=pg.get_by_text(s,exact=True)).last
   row.wait_for(state='visible')
   print('found',s,row.get_attribute('data-path'),flush=True)
   row.click()
   pg.wait_for_function("""titles=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(titles)""",arg=q['video'])
   assert pg.locator('.ep-timeline button').count()==len(q['items'])
   results.append([s,pg.url,q['video']]);print('ok',pg.url,flush=True)
  assert not errors,errors
 finally:
  print('errors',errors[:5],flush=True)
  pg.screenshot(path=str(Q/'menu.jpg'),type='jpeg')
  save(Q/'menu.json',dict(results=results,errors=errors));br.close()

