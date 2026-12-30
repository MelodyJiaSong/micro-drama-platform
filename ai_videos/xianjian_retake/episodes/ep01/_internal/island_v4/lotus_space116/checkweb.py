from compose import *
from playwright.sync_api import expect
import requests,concurrent.futures
root='http://127.0.0.1:8766'
meta=read(V/'preview.json');url=root+'/episode-preview?path='+V.as_posix()+'&v='+meta['editVersion']
errors=[]
def check(ref):
 r=requests.get(root+'/api/media',params={'path':ref['path']},timeout=30)
 assert r.ok and hashlib.sha256(r.content).hexdigest()==ref['sha256'],ref['path']
 return True
with sync_playwright() as pw,concurrent.futures.ThreadPoolExecutor(4) as ex:
 inputs=[ex.submit(check,ref) for g in meta['seedance']['groups']for ref in g['inputs']]
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1570,'height':950});p.set_default_timeout(15000)
 p.on('pageerror',lambda e:errors.append(str(e)[:150]))
 p.goto(url,wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v=p.locator('.ep-player video').first
 v.evaluate("""v=>{window.cov=[]; v.addEventListener('timeupdate',()=>cov.push(v.currentTime));v.currentTime=0;v.muted=true;v.volume=.37;v.playbackRate=2;return v.play()}""");p.wait_for_timeout(600)
 p.locator('.sd-switch button').last.click()
 z=v.evaluate('v=>[v.currentTime,v.volume,v.playbackRate,v.paused]');print('play',z,flush=True)
 assert z[0]>.1 and z[1:]==[.37,2,False]
 p.locator('.sd-switch button').first.click();nav=p.locator('[aria-selected=true][data-path]').all_text_contents();print(nav,flush=True)
 p.screenshot(path=str(L/'web.jpg'),quality=85)
 w=b.new_page(viewport={'width':1520,'height':980});w.set_default_timeout(14000);w.on('pageerror',lambda e:errors.append(str(e)[:150]))
 w.goto(url+'&scene=s34&shot=st35&view=seedance',wait_until='domcontentloaded')
 expect(w.locator('.sd-select select')).to_have_value('M031')
 w.screenshot(path=str(L/'web31.jpg'),quality=84)
 for j,g in enumerate(meta['seedance']['groups'],1):
  w.locator('.sd-select select').select_option(g['id'])
  expect(w.locator(".sd-line")).to_have_text(g['shots'][0]['text'])
  assert len(g['inputs'])==w.locator('.sd-files button').count()
  assert '\n'.join(w.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text('utf8')
  if j in [1,31,45,72,86,95]:
   w.locator('.sd-files button').first.click();assert w.locator('dialog img').evaluate('async e=>{await e.decode();return e.naturalWidth}')==1280
   w.locator('dialog header button').click()
 v2=w.locator('.ep-player video').first;v2.evaluate('v=>v.pause()');t=v2.evaluate('v=>v.currentTime');w.locator('.sd-switch button').first.click()
 assert v2.evaluate('v=>v.paused') and abs(t-v2.evaluate('v=>v.currentTime'))<.12
 w.goto(url+'&audio=1&scene=s37&shot=st27&view=seedance',wait_until='domcontentloaded')
 expect(w.locator('.sd-select select')).to_have_value('M086')
 assert w.locator('.ep-audio-frame img').evaluate('async e=>{await e.decode();return e.naturalWidth}')==1280
 w.screenshot(path=str(L/'clean.jpg'),quality=84)
 print('UI groups 95, inputs',sum(f.result()for f in inputs),'live',v.evaluate('v=>v.currentTime'),flush=True)
 w.close();p.bring_to_front()
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=230000)
 cov=p.evaluate('window.cov');missing=[i+1 for i,it in enumerate(meta['items'])if not any(it['t']<=a<it['end'] for a in cov)]
 stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',stats,'missed',missing,'errors',errors)
 dump(L/'web.json',dict(sha=meta['sha256'],url=url,stats=stats,missed=missing,nav=nav,errors=errors,groups=95,refs=len(inputs)))
 b.close()