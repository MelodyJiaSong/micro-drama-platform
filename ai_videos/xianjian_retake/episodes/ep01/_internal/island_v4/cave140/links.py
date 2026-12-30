from cut import *
from playwright.sync_api import sync_playwright
import re
urls=list(dict.fromkeys(re.findall(r'\((http[^)]+)\)',(d/'EP03-review.md').read_text('utf8').split('## 走迷宫')[0])))
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio'])
 pg=b.new_page();pg.set_default_timeout(12000)
 for url in urls:
  if 'shot=' not in url:continue
  x=read(Path(url.split('path=')[1].split('&')[0])/'preview.json')
  a=next(a for a in x['items'] if url.endswith('scene='+a['chapter']+'&shot='+a['shot']))
  assert pg.goto(url,wait_until='domcontentloaded').ok
  el=pg.locator('.ep-player video').first;el.wait_for(state='attached')
  pg.wait_for_function('v=>v.readyState>=2 && Math.abs(v.currentTime-'+str(a['t'])+')<0.4',arg=el.element_handle())
  print(a['key'],el.evaluate('v=>v.currentTime'),flush=True)
 b.close()
