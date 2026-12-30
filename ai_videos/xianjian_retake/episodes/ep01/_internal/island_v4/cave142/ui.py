from src import *
from playwright.sync_api import sync_playwright
z=read(q/'preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+q.as_posix()+'&v='+z['editVersion']+'&view=seedance'
with sync_playwright() as pw:
 br=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio'])
 page=br.new_page();page.goto(url);page.wait_for_selector('.ep-seg');page.wait_for_timeout(2500)
 print(page.locator('.sd-switch').inner_text(),page.url);print(page.locator('.ep-player video').first.evaluate('async v=>{await v.play();await new Promise(r=>setTimeout(r,900));return [v.paused,v.readyState,v.currentTime,v.error?.message,v.currentSrc]}'));print(page.locator('img').evaluate_all("els=>els.map(e=>e.getAttribute('src')).slice(0,0)"))
 br.close()



