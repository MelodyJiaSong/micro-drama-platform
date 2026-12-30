from base import *
from playwright.sync_api import sync_playwright
d=json.loads((o/'preview.json').read_text('utf8'))
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page();p.set_default_timeout(8000)
 url='http://127.0.0.1:8766/episode-preview?path='+o.as_posix()+'&v='+d['editVersion']
 p.goto(url);v=p.locator('video').first;v.wait_for();p.wait_for_timeout(1300)
 v.evaluate('v=>{v.playbackRate=4;v.currentTime=0;return v.play()}')
 for k in range(17):
  p.wait_for_timeout(4200)
  print(v.evaluate('v=>[v.currentTime,v.webkitAudioDecodedByteCount,v.paused,v.ended]'),p.locator('.ep-on.ep-seg').first.get_attribute('title'),flush=True)
  if v.evaluate('v=>v.ended'):break
 print(v.evaluate('v=>Array.from({length:v.played.length},(_,i)=>[v.played.start(i),v.played.end(i)])'),flush=True)
 p.locator('.sd-switch button').last.click()
 for n,g in enumerate(d['seedance']['groups']):
  p.locator('.sd-select select').first.select_option(index=n)
  p.locator('video').first.evaluate('v=>v.pause()')
  p.locator('.sd-prompt').evaluate('e=>e.open=true')
  with p.expect_download() as wait:p.locator('.sd-prompt button').last.click()
  assert sha(wait.value.path())==g['promptSha256'],n
 print('52 downloads match')
 b.close()

