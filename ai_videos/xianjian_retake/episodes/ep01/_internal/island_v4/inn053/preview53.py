from clips import *
from playwright.sync_api import sync_playwright,expect
from urllib.parse import unquote
def play(name):
 home=E/'previews'/name;d=read(home/'preview.json');tag=d['editVersion'];raw='cut'not in name
 url='http://127.0.0.1:8766/episode-preview?path='+rel(home)+'&v='+tag
 errors=[]
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome',headless=True)
  p=b.new_page(viewport={'width':1480,'height':935})
  p.on('pageerror',lambda e:errors.append(str(e)[:160]))
  for q in ([4,14,24] if raw else [67,68,72,0]):
   x=d['items'][q]
   shot=x['shot']
   p.goto(url+'&scene='+x['chapter']+'&shot='+shot,wait_until='domcontentloaded')
   p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
   p.wait_for_timeout(550)
   v=p.locator('.ep-player video').first
   if not raw:
    v.evaluate('v=>v.muted=true')
    p.locator(".ep-thumb").nth(q).click()
    p.wait_for_timeout(85)
    v.evaluate('v=>v.pause()')
   s=v.evaluate('v=>[v.currentTime,v.duration,v.paused,v.src]')
   print(q,shot,x['t'],s[:3],flush=True)
   assert abs(s[0]-x['t'])<.45 and abs(s[1]-d['duration'])<.11 and tag in s[3]
  p.goto(url,wait_until='domcontentloaded');p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  v=p.locator('.ep-player video').first
  if raw:
   v.evaluate('async v=>{v.muted=true;await v.play()}')
   p.locator('.sd-switch button').last.click()
   p.wait_for_timeout(450)
   assert v.evaluate('v=>!v.paused&&v.currentTime>0.1')
   v.evaluate('v=>v.pause()')
   for g in d['seedance']['groups']:
    p.locator('.sd-select select').select_option(g['id'])
    expect(p.locator('.sd-line')).to_have_text(g['shots'][0]['text'])
    assert p.locator('.sd-files button').count()==len(g['inputs'])
   v.evaluate('v=>v.pause()')
   p.locator('.sd-switch button').first.click()
   assert v.evaluate('v=>v.paused')
  v.evaluate('''async v=>{window.cov=[];v.addEventListener("timeupdate",()=>window.cov.push(v.currentTime));v.currentTime=0;v.muted=true;v.playbackRate=2;await v.play()}''')
  p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=270000)
  stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
  cov=p.evaluate('window.cov')
  missed=[q['title']for q in d['items']if not any(q['t']<=t<q['end']for t in cov)]
  print(stats,errors,missed)
  save(W/(name+'-played.json'),dict(at=now(),sha=d['sha256'],stats=stats,errors=errors,missed=missed,speed=2,muted=True))
  b.close()
if __name__=='__main__':play(sys.argv[1])


