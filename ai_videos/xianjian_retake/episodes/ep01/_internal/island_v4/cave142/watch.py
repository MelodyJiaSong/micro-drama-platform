from src import *
from playwright.sync_api import sync_playwright
import urllib.request,urllib.parse
host='http://127.0.0.1:8766'
with sync_playwright() as pw:
 br=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 for kind,file in [('video','preview.json'),('audio','audio_preview.json')]:
  z=read(q/file)
  url=host+'/episode-preview?path='+q.as_posix()+'&v='+z['editVersion']+'&view=seedance'+('&audio=1' if kind=='audio' else '')
  page=br.new_page();page.set_default_timeout(12000);page.goto(url);page.wait_for_selector('.ep-seg')
  v=page.locator('.ep-player '+kind).first;page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle());page.wait_for_timeout(900)
  for j,gg in enumerate(z['seedance']['groups'] if kind=='audio' else []):
   page.locator('.ep-seg').nth(j).click();page.wait_for_timeout(230)
   v.evaluate('v=>v.pause()')
   assert abs(v.evaluate('v=>v.currentTime')-z['items'][j]['t'])<.44,j
   assert '\n'.join(page.locator('.sd-prompt .sd-text p').all_text_contents())==Path(gg['promptPath']).read_text('utf8'),j
   if kind=='video':
    for f in gg['inputs']:
     data=urllib.request.urlopen(host+'/api/media?path='+urllib.parse.quote(f['path'],safe='')).read()
     assert hashlib.sha256(data).hexdigest()==f['sha256']
  print(kind,'all groups verified',flush=True)
  v.evaluate('v=>{v.currentTime=0;v.volume=.4;v.playbackRate=2;return v.play()}')
  page.wait_for_timeout(500)
  page.get_by_role('button',name='完整预览',exact=True).click()
  page.wait_for_timeout(500);print(v.evaluate('v=>[v.currentTime,v.paused,v.volume,v.playbackRate]'),flush=True)
  assert v.evaluate('v=>v.currentTime>.25 && !v.paused')
  v.evaluate('v=>v.pause()');tt=v.evaluate('v=>v.currentTime')
  page.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
  assert v.evaluate('v=>[v.currentTime,v.paused,v.volume,v.playbackRate]')==[tt,True,.4,2]
  page.get_by_role('button',name='完整预览',exact=True).click()
  v.evaluate('v=>v.play()')
  for t in range(16):
   page.wait_for_timeout(2000);state=v.evaluate('v=>[v.currentTime,v.ended,v.paused,v.readyState,v.error?.message]');print(state,flush=True)
   if state[1]:break
  assert state[1]
  print(kind,'ended',flush=True);page.close()
 br.close()
