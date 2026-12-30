from base import *
from playwright.sync_api import sync_playwright
d=json.loads((o/'preview.json').read_text('utf8'))
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',args=['--autoplay-policy=no-user-gesture-required']);p=b.new_page(viewport={'width':1520,'height':940});p.set_default_timeout(6000)
 p.goto('http://127.0.0.1:8766/episode-preview?path='+o.as_posix()+'&v='+data['editVersion'])
 v=p.locator('video').first;v.wait_for();p.wait_for_timeout(800)
 def status():return v.evaluate('v=>[v.currentTime,v.paused,v.playbackRate,v.volume,v.webkitAudioDecodedByteCount,v.ended]'),p.locator('.ep-seg.ep-on').first.get_attribute('title')
 print(status(),flush=True)
 v.evaluate('v=>{window.film=v;v.playbackRate=1.5;v.volume=.45}')
 p.locator('.sd-switch button').last.click();print(status(),flush=True)
 for n in [0,15,24,30,34,39,48,51]:
  p.locator('.ep-seg').nth(n).click()
  p.wait_for_timeout(180);v.evaluate('v=>v.pause()')
  print(n,status(),p.locator('.sd-select select').first.input_value(),flush=True)
  assert abs(status()[0][0]-d['items'][n]['t'])<1
  assert p.locator('.sd-select select').first.input_value()==d['seedance']['groups'][n]['id']
 p.locator('.sd-select select').first.select_option(index=24);p.wait_for_timeout(200)
 v.evaluate('v=>v.play()');p.locator('.sd-switch button').first.click();p.wait_for_timeout(350);print(status(),flush=True)
 assert v.evaluate('v=>v===window.film&&!v.paused')
 v.evaluate('v=>{v.currentTime=0;v.playbackRate=3;return v.play()}')
 for k in range(24):
  p.wait_for_timeout(4500);print(status(),flush=True)
  if v.evaluate('v=>v.ended||v.paused'):break
 print(v.evaluate('v=>Array.from({length:v.played.length},(_,i)=>[v.played.start(i),v.played.end(i)])'))
 b.close()
