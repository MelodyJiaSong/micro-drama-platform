import json,sys,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
I=Path(__file__).resolve().parent;E=I.parent;R=E.parents[3]
base='http://127.0.0.1:8766'
def run(b,k):
 root=E/'previews'/(k+'_v2');data=json.loads((root/'preview.json').read_text('utf8'));groups=data['seedance']['groups']
 t=b.new_page(viewport={'width':1500,'height':930});t.set_default_timeout(18000)
 url=base+'/episode-preview?path='+root.relative_to(R).as_posix()
 pivot=data['items'][28]['t']-.2;t.goto(url);v=t.locator('.ep-player video').first
 t.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
 t.wait_for_timeout(1350);print(k,v.evaluate('v=>[v.duration,v.videoWidth,v.currentSrc]'),flush=True)
 assert abs(v.evaluate('v=>v.duration')-181.375)<1/24
 assert v.evaluate('v=>v.videoWidth')==(2560 if k=='blocking' else 1920)
 nav=t.locator('.ep-links a').all_inner_texts();print(nav,flush=True)
 assert '白模' in nav
 assert t.locator('.ep-seg').count()==56
 def click(label):t.get_by_role('button',name=label,exact=True).first.click()
 def wait(a):
  try:t.wait_for_function('a=>Math.abs(document.querySelector(".ep-player video").currentTime-a)<.3 && !document.querySelector(".ep-player video").seeking',arg=a,timeout=5000)
  except Exception:
   print('seek check',a,v.evaluate('v=>[v.currentTime,v.currentSrc,v.seeking,v.error?.message]'),flush=True)
   raise
 v.evaluate('(v,p)=>{v.pause();v.volume=.34;v.playbackRate=1.25;v.currentTime=p}',pivot);wait(pivot)
 click('Seedance 镜头与参考');assert v.evaluate('v=>v.paused');wait(pivot)
 v.evaluate('v=>v.play()');t.wait_for_function("()=>document.querySelector('.sd-select select')?.value=='G029'",timeout=6000)
 assert t.locator('.sd-select select').input_value()=='G029'
 if k=='blocking':
  click('几何走位');assert v.get_attribute('data-layer')=='geometry';assert not v.evaluate('v=>v.paused');click('电影预演')
 else:click('完整预览')
 assert v.evaluate('v=>!v.paused && v.volume==.34 && v.playbackRate==1.25 && v.currentTime>0')
 v.evaluate('v=>v.pause()')
 for n in [0,1,9,19,33,46,55]:
  t.locator('.ep-seg').nth(n).click();wait(data['items'][n]['t']);t.wait_for_function("n=>document.querySelectorAll('.ep-seg')[n]?.classList.contains('ep-on')",arg=n);v.evaluate('v=>v.pause()')
 click('Seedance 镜头与参考')
 for g in (groups if k=='blocking' else groups[::20]):
  t.locator('.sd-select select').select_option(g['id']);v.evaluate('v=>v.pause()')
  wait(data['items'][g['shots'][0]['item']-1]['t'])
  txt='\n'.join(t.locator('.sd-text p').all_text_contents());assert txt==(R/g['promptPath']).read_text('utf8'),g['id']
  assert t.locator('.sd-files button').count()==len(g['inputs'])
 for a in [0,-1]:
  t.locator('.sd-files button').nth(a).click();t.wait_for_function('()=>document.querySelector("dialog img")?.naturalWidth>0||document.querySelector("dialog video")?.currentTime>0')
  assert t.locator('dialog a[download]').count()==1;click('关闭')
 v.evaluate('v=>{v.currentTime=180.5;return v.play()}');t.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 if k=='blocking':
  t.goto(url+'&view=geometry');t.wait_for_function("()=>document.querySelector('.ep-player video')?.dataset.layer=='geometry' && document.querySelector('.ep-player video').readyState>=2")
  v.evaluate('v=>v.currentTime=60');wait(60);t.screenshot(path=str(I/'geometry-v2.jpg'))
  t.goto(url+'&view=seedance');t.locator('.sd-line').wait_for()
 print('OK',k,flush=True);t.close()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for k in sys.argv[1:]:run(b,k)
 b.close()