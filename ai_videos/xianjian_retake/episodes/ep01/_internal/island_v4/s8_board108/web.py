from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
w=Path(__file__).resolve().parent;d=w.parents[2];q=d/'previews/ep03_s8_board108'
z=json.loads((q/'preview.json').read_bytes())
assert hashlib.sha256(Path(z['video']).read_bytes()).hexdigest()==z['sha256']
url='http://127.0.0.1:8766/episode-preview?path='+q.relative_to(Path.cwd()).as_posix()+'&v='+z['editVersion']
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 page=br.new_page();page.goto(url)
 v=page.locator('.ep-player video').first;v.wait_for(state='attached')
 page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle())
 print(url,v.evaluate('v=>[v.currentSrc,v.duration]'),flush=True)
 assert abs(v.evaluate('v=>v.duration')-z['duration'])<.1
 assert page.locator('.ep-seg').count()==10
 for j in [*range(1,10),0]:
  page.locator('.ep-seg').nth(j).click();page.wait_for_timeout(175)
  assert abs(v.evaluate('v=>v.currentTime')-z['items'][j]['t'])<.53,j
 v.evaluate('v=>{v.playbackRate=1.5;return v.play()}')
 page.wait_for_function('v=>v.ended',arg=v.element_handle(),timeout=25000)
 print('ended',v.evaluate('v=>v.currentTime'))
 br.close()

