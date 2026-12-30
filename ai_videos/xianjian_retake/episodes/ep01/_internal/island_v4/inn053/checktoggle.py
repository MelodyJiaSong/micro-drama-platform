from base53 import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel="chrome",headless=True)
 p=b.new_page()
 url=read(W/'delivery.json')['urls'][0]
 p.goto(url+'&view=seedance')
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v=p.locator('.ep-player video').first
 for key in ['B05','B19','B28']:
  p.locator('.sd-select select').select_option(key)
  p.wait_for_timeout(280)
  v.evaluate('v=>{v.muted=true;v.pause()}')
  x=v.evaluate('v=>v.currentTime')
  p.locator('.sd-switch button').first.click()
  assert v.evaluate('v=>v.paused') and abs(v.evaluate('v=>v.currentTime')-x)<.1
  v.evaluate('v=>v.play()')
  p.wait_for_timeout(540)
  p.locator('.sd-switch button').last.click()
  assert v.evaluate('v=>!v.paused')and v.evaluate('v=>v.currentTime')>x+.3
  print(key,x,v.evaluate('v=>v.currentTime'))
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=12500)
 print('finished at',v.evaluate('v=>v.currentTime'))
 b.close()
