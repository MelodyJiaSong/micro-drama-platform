from playwright.sync_api import sync_playwright
from pathlib import Path
import requests,hashlib
out=Path(__file__).resolve().parent
with sync_playwright()as p:
 br=p.chromium.launch(channel='chrome');pg=br.new_page(viewport=dict(width=1450,height=995))
 pg.set_default_timeout(30000);pg.goto('http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G003&view=casting&who=c6_醉道士',wait_until='domcontentloaded')
 try:
  pg.locator('.cast-grid .cast-img').first.wait_for()
  pg.wait_for_function('()=>Array.from(document.querySelectorAll(".cast-img img")).slice(0,6).every(x=>x.naturalWidth>1400)')
  for n in range(41,47):
   loc=pg.locator('.cast-img').nth(n-41)
   assert 'J'+str(n)==loc.inner_text()
   loc.click()
   pg.locator('dialog[open] img').first.wait_for()
   pg.wait_for_function('()=>document.querySelector("dialog[open] img").naturalWidth>1400')
   pg.keyboard.press('Escape');pg.locator('dialog').wait_for(state='hidden')
  print('gallery',pg.locator('.cast-img').count())
  p0=requests.get('http://127.0.0.1:8766/api/media',params={'path':(out/'J41-J46.zip').relative_to(Path.cwd()).as_posix()})
  print(p0.status_code,len(p0.content),p0.url)
  assert p0.content==(out/'J41-J46.zip').read_bytes()
 finally:
  print(pg.locator('body').inner_text()[-140:])
  pg.screenshot(path=str(out/'gallery.jpg'),type='jpeg')
  br.close()
