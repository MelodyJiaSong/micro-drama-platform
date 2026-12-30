from inventory import *
sys.path.insert(0,str(Path.cwd()))
from playwright.sync_api import sync_playwright
from tools import scene_review as sr
from urllib.parse import unquote
log=read(u/'scene-links.json');d=e.parents[1];results={}
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--mute-audio'])
 page=b.new_page(viewport={'width':1490,'height':960});page.set_default_timeout(18000)
 epurl=read(u/'links.json')['episode']; assert page.goto(epurl,wait_until='domcontentloaded').ok
 for key in ['s34','s35','s36','s37']:
  assert page.locator(f'.tabs a[href$="/ep01/{key}"]').count()>=1,key
 print('episode',epurl,flush=True)
 for key,scene in log['scenes'].items():
  page.close();page=b.new_page(viewport={'width':1490,'height':960});page.set_default_timeout(32000)
  data=read(scene['archive']);sn=sr.Scene(d.name,e.name,key)
  assert page.goto(scene['url']+'#'+scene['codes'][0],wait_until='domcontentloaded').ok
  assert page.locator('article.case').count()==sum(len(r['issues'])for r in sn.rounds)
  present=page.locator('.recap header a').evaluate_all('ls=>ls.map(a=>decodeURIComponent(a.href))')
  assert any(data['after']['path']in href and 'audio=1' not in href for href in present),present
  assert any(data['storyboard']['path']in href and 'audio=1'in href for href in present),present
  for it in data['issues']:
   code=sn.codes[it['id']];article=page.locator('#'+code)
   assert article.count()==1
   detail=article.locator('details').first
   if not detail.evaluate('x=>x.open'):detail.locator('summary').first.click()
   assert it['problem']in article.inner_text() and it['analysis']['cause']in article.inner_text()
   assert article.locator('.assets figure').count()==sum(len(ma['refs'])for ma in it['materials'])
   for k,ma in enumerate(it['materials']):assert article.locator('.material pre').nth(k).text_content()==Path(ma['prompt']).read_text('utf8')
   tests={}
   for ix,side in enumerate(['before','after']):
    v=article.locator('.pair video').nth(ix);src=unquote(v.get_attribute('src'))
    assert data[side]['video']in src and '#t='in src
    st,ed=map(float,src.split('#t=')[1].split(','))
    section=[data[side]['items'][shot]for shot in it['shots']]
    assert abs(section[0]['t']-st)<.001 and abs(section[-1]['end']-ed)<.001
    v.scroll_into_view_if_needed()
    print(code,side,st,ed,flush=True)
    v.evaluate('v=>{v.muted=true;v.preload="auto";return true}')
    page.wait_for_function('v=>v.readyState>=2&&!v.seeking',arg=v.element_handle())
    v.evaluate('async v=>{await v.play();return true}')
    page.wait_for_function('([v,t])=>v.readyState>=2 && v.currentTime>t+0.04',arg=[v.element_handle(),st],polling=25)
    current=v.evaluate('v=>{v.pause();return [v.currentTime,v.duration,v.videoWidth,v.error?.message]}')
    assert st<current[0]<=ed+.1 and current[2:]==[1280,None] and abs(current[1]-read(Path(data[side]['path'])/'preview.json')['duration'])<.02,(code,st,ed,current)
    tests[side]=dict(bounds=[st,ed],player=current)
   results[code]=dict(pictures=article.locator('.assets figure').count(),plays=tests)
   write(u/'scene-playback.json',results)
   if detail.evaluate('x=>x.open'):detail.locator('summary').first.click()
  print(key,len(data['issues']),flush=True)
  write(u/'scene-playback.json',results)
 b.close()
assert len(results)==sum(len(z['codes']) for z in log['scenes'].values())
