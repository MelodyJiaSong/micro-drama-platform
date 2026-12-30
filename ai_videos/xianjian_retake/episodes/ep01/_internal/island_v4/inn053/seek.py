from base53 import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page()
 for url,start in zip(read(W/'delivery.json')['urls'][3:5],[188,62]):
  p.goto(url+'#t='+str(start))
  p.wait_for_function('()=>document.querySelector("video")?.readyState>=2')
  v=p.locator('video').first;v.evaluate('v=>{v.muted=true;return v.play()}');p.wait_for_timeout(700)
  x=v.evaluate('v=>[v.currentTime,v.duration,v.readyState,v.paused]');print(x);assert start<x[0]<start+6
 b.close()
