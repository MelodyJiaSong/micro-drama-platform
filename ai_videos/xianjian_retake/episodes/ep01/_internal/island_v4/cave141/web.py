from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
w=Path(__file__).parent;d=w.parents[2];q=d/'previews/ep03_peach141';z=json.loads((q/'preview.json').read_text('utf8'))
url='http://127.0.0.1:8766/episode-preview?path='+q.relative_to(Path.cwd()).as_posix()+'&v='+z['editVersion']
result=dict(url=url,marks={})
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 page=b.new_page(viewport={'width':1450,'height':950});page.set_default_timeout(18000)
 for key in ('st15','st21','st6','st2'):
  u=url+('&scene=s38&shot='+key if key!='st2' else '')
  assert page.goto(u,wait_until='domcontentloaded').ok
  v=page.locator('.ep-player video').first;v.wait_for(state='attached')
  x=next(a for a in z['items'] if a['shot']==key)
  page.wait_for_function('v=>v.readyState>=2 && Math.abs(v.currentTime-'+str(x['t'])+')<0.4',arg=v.element_handle())
  assert page.locator('.ep-seg').count()==20
  assert abs(v.evaluate('v=>v.duration')-z['duration'])<.05
  v.evaluate('v=>v.play()');page.wait_for_function('v=>v.currentTime>'+str(x['t']+.25),arg=v.element_handle())
  result['marks'][key]=v.evaluate('v=>{v.pause();return v.currentTime}')
  if key=='st15':page.screenshot(path=str(w/'web.jpg'))
 v.evaluate('v=>{v.playbackRate=4;v.currentTime=0;return v.play()}');page.wait_for_function('v=>v.ended',arg=v.element_handle(),timeout=50000)
 result['fullPlayback']=v.evaluate('v=>[v.currentTime,v.videoWidth,v.videoHeight,v.getVideoPlaybackQuality().totalVideoFrames]')
 b.close()
(w/'web.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(result)

