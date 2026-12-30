from playwright.sync_api import sync_playwright
import json
from pathlib import Path
base='http://127.0.0.1:8849/'
data=json.loads(Path('timing.json').read_text('utf8'))
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 t=b.new_page(viewport=dict(width=390,height=815))
 t.set_default_timeout(6000)
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(base+'map.html')
 links=t.locator('[data-shot]').evaluate_all('els=>els.map(e=>[+e.dataset.shot,e.href,e.textContent])')
 print(len(links),t.evaluate('document.body.scrollWidth'))
 for k,url,stamp in links:
  m,s=map(int,stamp.split(':'))
  assert m*60+s==int(data[k-1]['start']) and url.endswith('atlas.html?shot='+str(k))
 for j in [0,1,2]:
  t.locator('button').nth(j).click()
  print(t.inner_text('output'))
 for k,url,_ in links:
  t.goto(url,wait_until='domcontentloaded')
  t.wait_for_function("audio.readyState>=1")
  print(k,t.evaluate("[last,audio.currentTime,at,S[at-1].start]"),flush=True)
  t.wait_for_function("k=>last===k-1 && $('cover').hidden && Math.abs(audio.currentTime-S[k-1].start)<.2",arg=k)
 print('links OK')
 t.click('#mode')
 for w in [390,1200]:
  t.set_viewport_size(dict(width=w,height=820))
  print(t.evaluate("""()=>{let bad=[];for(const s of S){draw(s.start+(s.end-s.start)*.87);if($('plot').scrollHeight>$('plot').clientHeight+3||$('plot').scrollWidth>$('plot').clientWidth+3||$('note').getBoundingClientRect().bottom>$('sub').getBoundingClientRect().top+1)bad.push(s.k)}return bad}"""))
 print(errors)
 assert not errors
 b.close()
