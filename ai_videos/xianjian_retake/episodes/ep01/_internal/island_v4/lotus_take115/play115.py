from select115 import *
out=scene
info=read(out/"preview.json")
from playwright.sync_api import sync_playwright
from time import monotonic
errors=[];links={}
with sync_playwright()as pw:
 b=pw.chromium.launch(channel="chrome",headless=True)
 for home,query,expected in [(out,'&scene=s36&shot=st31',info['items'][63]['t']),(out,'&scene=s37&shot='+info['items'][85]['shot'],info['items'][85]['t']),(out,'',0)]:
  d=read(home/'preview.json');url='http://127.0.0.1:8766/episode-preview?path='+rel(home)+'&v='+d['editVersion']+query
  p=b.new_page(viewport={'width':1480,'height':935});p.on('pageerror',lambda e:errors.append(str(e)[:160]))
  p.goto(url,wait_until='domcontentloaded');p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2');p.wait_for_timeout(890)
  v=p.locator('.ep-player video').first
  state=v.evaluate('v=>[v.currentTime,v.duration,v.paused,v.src]');active=p.locator('[aria-selected=true][data-path]').all_text_contents()
  print(state[:3],active,flush=True)
  assert abs(state[0]-expected)<.22 and abs(state[1]-d['duration'])<.11 and d['editVersion']in state[3]
  assert active
  links[url]=dict(state=state,active=active)
  if query:
   p.screenshot(path=str(W/('jump-'+home.name+'.jpg')),quality=78);p.close();continue
  v.evaluate("""async v=>{window.cov=[];v.addEventListener('timeupdate',()=>window.cov.push(v.currentTime));v.currentTime=0;v.muted=true;v.playbackRate=1.5;await v.play()}""")
  p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=180000)
  stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
  cov=p.evaluate('window.cov')
  missed=[q['title']for q in d['items'] if not any(q['t']<=t<q['end']for t in cov)]
  print('played',stats,'missing',missed,'errors',errors)
  save(W/'played.json',dict(at=now(),links=links,full=d['sha256'],stats=stats,errors=errors,missed=missed,speed=1.5))
 b.close()

