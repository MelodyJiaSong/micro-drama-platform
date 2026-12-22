from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 t=b.new_page(viewport={'width':820,'height':684})
 t.goto(Path('atlas.html').resolve().as_uri())
 t.add_style_tag(content='*{transition:none!important}')
 for n,u in enumerate([0,.29,.5,.74,.78,.64]):
  if n:t.evaluate("([i,u])=>{let s=S[i];$('cover').hidden=true;draw(s.start+(s.end-s.start)*u)}",[[0,0,0,1,2,9][n],u])
  t.locator('#film').screenshot(path='sampleFirst%d.png'%n)
 b.close()
