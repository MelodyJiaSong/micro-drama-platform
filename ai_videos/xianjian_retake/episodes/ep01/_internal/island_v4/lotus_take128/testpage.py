from units import *
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
p=W/sys.argv[1];v=read(p/'review.json');d=read(Path(v['path'])/'preview.json')
url=v['url'];assert d['sha256']==sha(d['video'])==v['sha']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1440,'height':926})
 page.set_default_timeout(25000)
 err=[];page.on('pageerror',lambda e:err.append(str(e)[:165]))
 page.goto(url,wait_until='domcontentloaded')
 page.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 page.wait_for_timeout(740)
 video=page.locator('.ep-player video').first
 duration=video.evaluate('v=>v.duration')
 assert abs(duration-d['duration'])<.1
 assert d['editVersion'] in video.evaluate('v=>v.src')
 assert page.locator('.ep-seg').count()==len(d['items'])
 video.evaluate('async v=>{v.muted=true;v.volume=.64;v.playbackRate=1;await v.play()}')
 page.wait_for_timeout(810)
 page.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
 page.wait_for_timeout(430)
 cur=video.evaluate('v=>[v.currentTime,v.volume,v.playbackRate,v.paused]')
 assert cur[0]>.45 and cur[1:]==[.64,1,False],cur
 video.evaluate('v=>v.pause()')
 seek=page.locator('.sd-select select')
 verified=[];cnt=0
 for g in d['seedance']['groups']:
  seek.select_option(g['id']);page.wait_for_function('id=>document.querySelector(".sd-select select")?.value===id',arg=g['id'])
  page.wait_for_timeout(35)
  assert '\n'.join(page.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text('utf8'),g['id']
  assert len(g['inputs'])==page.locator('.sd-files button').count()
  for a in g['inputs']:assert sha(a['path'])==a['sha256'];cnt+=1
  if len(verified)in {0,1,2,len(d['seedance']['groups'])-1}:
   page.locator('.sd-files button').first.click()
   link=page.locator('dialog a').evaluate('e=>e.href')
   req=page.request.get(link)
   assert req.ok and hashlib.sha256(req.body()).hexdigest()==g['inputs'][0]['sha256']
   page.locator('dialog header button').click()
  verified.append(g['id'])
 page.get_by_role('button',name='完整预览',exact=True).click()
 page.wait_for_timeout(200)
 for idx in sorted(set([len(d['items'])-1,len(d['items'])//2,2,0])):
  page.locator('.ep-seg').nth(idx).click()
  page.wait_for_function('(t)=>Math.abs(document.querySelector(".ep-player video").currentTime-t)<.55',arg=d['items'][idx]['t'])
  page.wait_for_function('()=>document.querySelector(".ep-player video").readyState>=2')
  video.evaluate('v=>v.pause()')
 page.screenshot(path=str(p/'browser.png'))
 page.goto("about:blank")
 page.goto(url,wait_until="domcontentloaded")
 page.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=3')
 page.wait_for_timeout(1600)
 video.evaluate('async v=>{v.muted=true;v.playbackRate=1;window.track=[];for(let e of ["ended","pause","play","stalled","seeking","error"])v.addEventListener(e,()=>window.track.push([e,v.currentTime]));await v.play()}')
 try:page.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=int(1000*duration+60000))
 except Exception:
  print(video.evaluate('v=>[v.currentTime,v.readyState,v.error?.message,v.paused,track.slice(-8)]'),flush=True)
  raise
 r=video.evaluate('v=>[v.currentTime,v.webkitAudioDecodedByteCount,v.webkitVideoDecodedByteCount,v.getVideoPlaybackQuality().totalVideoFrames]')
 assert r[1]>0 and r[2]>0 and r[3]>duration*23
 write(p/'screen.json',dict(at=utc(),url=url,version=v['sha'],played=r,groups=verified,refs=cnt,errors=err))
 b.close()
 print('played',r,len(verified),cnt,err[:2])
 assert not err
