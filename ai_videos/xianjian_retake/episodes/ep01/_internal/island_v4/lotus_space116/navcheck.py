from compose import *
from playwright.sync_api import expect
url='http://127.0.0.1:8766/episode-preview?path='+V.as_posix()+'&v='+read(V/'preview.json')['editVersion']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1520,'height':948});p.set_default_timeout(16000);p.goto(url+'&scene=s37&shot=st27',wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 p.wait_for_timeout(2200)
 v=p.locator('.ep-player video').first
 print('current',v.evaluate("v=>v.currentTime"))
 active=p.locator('[aria-selected=true][data-path]').all_text_contents();print('active',active)
 print('nav matches',p.locator('[data-path*="lotus_space116"]').count())
 print('name',p.locator('body').inner_text().count('95 镜机位'))
 p.screenshot(path=str(L/'nav.jpg'),quality=87)
 assert abs(v.evaluate("v=>v.currentTime")-178.71)<.17
 assert active
 b.close()