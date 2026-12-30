from src import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio'])
 page=br.new_page();page.goto((q/'index.html').resolve().as_uri())
 assert page.locator('section').count()==16
 print(page.evaluate('''async()=>{const vs=[...document.querySelectorAll('video')];for(const v of vs){v.muted=true;await v.play();v.pause()}return vs.map(x=>x.duration)}'''))
 br.close()
