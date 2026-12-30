from ui import *
import hashlib,requests,concurrent.futures
with sync_playwright() as rt:
 br=rt.chromium.launch(channel="chrome",args=['--autoplay-policy=no-user-gesture-required'])
 p=br.new_page(viewport={'width':1500,'height':930});p.set_default_timeout(6000)
 r=p.goto(base+urls[0]);assert r.status==200
 print(p.locator('body').inner_text()[:300],flush=True)
 p.locator('details').evaluate_all('ds=>ds.forEach(d=>d.open=true)')
 print(p.locator('video').count(),p.locator('audio').count(),p.locator('.material').count(),flush=True)
 for g,txt in zip(d['seedance']['groups'],p.locator('.material pre').all_text_contents(),strict=True):assert txt==Path(g['promptPath']).read_text('utf8')
 links=p.locator('.material a[download]').evaluate_all('as=>as.map(a=>a.href)')
 def verify(pair):
  url,ref=pair
  r=requests.get(url,timeout=25)
  assert r.status_code==200 and hashlib.sha256(r.content).hexdigest()==ref['sha256'],url
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(verify,zip(links,[r for g in d['seedance']['groups'] for r in g['inputs']],strict=True)))
 print('verified',len(links),flush=True)
 print(p.locator('a[href*="ep04_s44_block10"]').first.get_attribute('href'),flush=True)
 p.goto(base+urls[2]);v=p.locator('video').first;v.wait_for();p.wait_for_timeout(700);print(v.evaluate('v=>[v.currentSrc,v.duration]'),flush=True)
 p.locator('.sd-switch button').last.click()
 for n,g in enumerate(d['seedance']['groups']):
  p.locator('.ep-seg').nth(n).click();p.wait_for_timeout(180);v.evaluate('v=>v.pause()')
  print(p.locator('.ep-on.ep-seg').first.get_attribute('title'),p.locator('.sd-select select').first.input_value(),flush=True)
  assert p.locator('.sd-select select').first.input_value()==g['id']
 v.evaluate('v=>{window.m=v;v.currentTime=0;v.volume=.45;v.playbackRate=2;return v.play()}')
 p.locator('.sd-switch button').first.click()
 assert v.evaluate('v=>v===window.m&&v.volume==.45&&v.playbackRate==2&&!v.paused')
 p.wait_for_timeout(19300)
 print(v.evaluate('v=>[v.ended,v.played.start(0),v.played.end(0),v.webkitAudioDecodedByteCount]'),flush=True)
 assert v.evaluate('v=>v.ended&&v.played.end(0)>37')
 p.goto(base+urls[1]);v=p.locator('video').first;v.wait_for();v.evaluate('v=>v.play()');p.wait_for_timeout(550)
 print(v.evaluate('v=>[v.currentTime,v.currentSrc]'),flush=True)
 br.close()
