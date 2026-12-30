from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).resolve().parent;d=w.parents[2];q=d/'previews/ep03_sign141'
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 page=b.new_page();page.set_default_timeout(9000)
 for mode,file in [('video','preview.json'),('audio','audio_preview.json')]:
  z=json.loads((q/file).read_text('utf8'));url='http://127.0.0.1:8766/episode-preview?path='+q.relative_to(Path.cwd()).as_posix()+'&v='+z['sha256'][:12]+('&audio=1' if mode=='audio' else '')
  page.goto(url,wait_until='domcontentloaded');v=page.locator('.ep-player '+mode).first;v.wait_for(state='attached')
  page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle())
  v.evaluate('v=>{v.playbackRate=1.5;v.volume=.4;return v.play()}')
  page.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
  page.wait_for_function('v=>!v.paused&&v.currentTime>.16',arg=v.element_handle())
  tt=v.evaluate('v=>{v.pause();return [v.currentTime,v.paused,v.volume,v.playbackRate]}')
  assert tt[2:]==[.4,1.5]
  page.get_by_role('button',name='完整预览',exact=True).click()
  assert v.evaluate('v=>[v.currentTime,v.paused,v.volume,v.playbackRate]')==tt
  for j in [1,2,0]:
   page.locator('.ep-seg').nth(j).click();page.wait_for_timeout(190)
   assert abs(v.evaluate('v=>v.currentTime')-z['items'][j]['t'])<.37
  v.evaluate('v=>v.play()');page.wait_for_function('v=>v.ended',arg=v.element_handle())
  print(url,'passed',flush=True)
 b.close()
