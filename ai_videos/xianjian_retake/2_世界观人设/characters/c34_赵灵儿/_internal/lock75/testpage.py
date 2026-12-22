from asset import *
from playwright.sync_api import sync_playwright
import requests
fail=[]
with sync_playwright()as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 pg=br.new_page(viewport=dict(width=1400,height=970));pg.set_default_timeout(13000)
 pg.on('pageerror',lambda e:fail.append(str(e)))
 pg.on('response',lambda r:fail.append([r.status,r.url])if r.status>=400 else None)
 pg.goto(home,wait_until='domcontentloaded');pg.wait_for_timeout(4300);print(pg.url,pg.locator('body').inner_text()[-750:]);print(fail[:3]);print(pg.locator('video').count(),pg.locator('.pc-studies').count());pg.screenshot(path=str(w/'inspect.jpg'));br.close()
