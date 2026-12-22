from folio import *
from playwright.sync_api import sync_playwright
import requests
url='http://127.0.0.1:8779/linger8/card/'
with sync_playwright()as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1300,height=950));pg.set_default_timeout(40000);bad=[]
 pg.on('pageerror',lambda e:bad.append(str(e)))
 pg.on('response',lambda r:bad.append([r.status,r.url])if r.status>=400 else None)
 pg.goto(url,wait_until='domcontentloaded')
 assert pg.locator('.still').count()==116
 pg.locator('video').evaluate('async e=>{e.muted=true;await e.play();await new Promise(r=>setTimeout(r,480));e.pause();if(e.currentTime<.1)throw Error("no playback")}')
 pg.screenshot(path=str(w/'folio.jpg'))
 pg.locator('.still img').evaluate_all("els=>els.forEach(x=>x.loading='eager')")
 pg.wait_for_function('()=>[...document.images].every(i=>!i.getAttribute("src")||i.complete&&i.naturalWidth>0)')
 assert pg.locator('#episodes a').count()==10
 pg.locator('.still').first.click();pg.keyboard.press('ArrowRight');assert pg.locator('#large').get_attribute('src')=='stills/435.png'
 pg.keyboard.press('Escape')
 pg.set_viewport_size(dict(width=390,height=844));pg.evaluate('scrollTo(0,0)')
 assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not bad,bad[:2]
 b.close()
with requests.get(url+'ZL75.zip',stream=True)as r:
 h=hashlib.sha256()
 for chunk in r.iter_content(256*1024):h.update(chunk)
 assert h.hexdigest()==sha(site/'ZL75.zip')
print('OK',url,116)

