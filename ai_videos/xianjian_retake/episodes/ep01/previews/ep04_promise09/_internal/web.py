from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':1520,'height':940});p.set_default_timeout(6000)
 p.goto('http://127.0.0.1:8766/episode-preview?path='+o.as_posix()+'&v='+data['editVersion'])
 p.wait_for_selector('video');p.wait_for_timeout(1200)
 print(p.locator('video').evaluate_all('vs=>vs.map(v=>[v.currentSrc,v.duration,v.paused,v.loop])'))
 print(p.locator('body').inner_text()[-520:])
 print(p.locator('button').evaluate_all("bs=>bs.filter(b=>/Seedance|S44|S47|S52|分镜|整集/.test(b.title+b.textContent)).slice(-12).map(b=>[b.className,b.title,b.textContent.slice(0,35)])"))
