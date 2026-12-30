from publish import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 t=b.new_page(viewport={'width':1500,'height':930});t.set_default_timeout(12000);t.on('pageerror',lambda e:print(str(e)[:170]))
 t.goto(base+link(sys.argv[1]));t.wait_for_timeout(2300);print(t.locator('body').inner_text()[:510]);print(t.locator('video').first.evaluate('v=>[v.currentSrc,v.duration,v.videoWidth,v.readyState]'));print(t.locator('button').evaluate_all('els=>els.slice(0,13).map(e=>[e.innerText,e.title,e.className])'));t.screenshot(path=str(I/'browser.jpg'));b.close()