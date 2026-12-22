from scout import *
from playwright.sync_api import sync_playwright
url='http://127.0.0.1:8766/evals/dataset/'
s=rd(R/'specs/development/ai_video_management/_internal/eval_suite/presentation.json')
with sync_playwright()as pp:
 br=pp.chromium.launch(channel='chrome',headless=True);pg=br.new_page();pg.set_default_timeout(9000)
 errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('response',lambda r:errs.append(str(r.status)+' '+r.url[:168])if r.status>=400 and 'favicon'not in r.url else None)
 checked={}
 for i in range(47,52):
  id='TC-%04d'%i;q=s[id]
  pg.goto(url+id);pg.wait_for_timeout(660)
  t=pg.locator('body').inner_text()
  print(pg.url,len(t),q['question']in t,q['expected']in t,errs[-1:],flush=True)
  if i==47:print(t[-474:],flush=True)
  assert pg.url.endswith(id) and q['question']in t and q['expected']in t
  pg.get_by_text('TC-%04d'%(47 if i!=47 else 48),exact=False).first.click();pg.wait_for_timeout(330)
  pg.get_by_text(id,exact=False).first.click();pg.wait_for_timeout(280)
  assert pg.url.endswith(id) and q['expected']in pg.locator('body').inner_text()
  checked[id]=pg.url
 br.close();print(errs[:3]);wr(I/'clickcases.json',dict(checked=checked,errors=errs))
