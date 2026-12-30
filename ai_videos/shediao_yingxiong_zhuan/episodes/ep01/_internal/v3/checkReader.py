from edition import *
from playwright.sync_api import sync_playwright
from urllib.parse import parse_qs,urlsplit
import sys
path=E/'逐镜审看.html';tag=sys.argv[1];name='reader-'+tag
results=dict(page=sha(path),n=0,assets=0,modes=[],sizes=[],issues=[])
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 t=browser.new_page(viewport={'width':1616,'height':1055});t.set_default_timeout(95000)
 t.on('pageerror',lambda e:results['issues'].append(str(e)[:350]))
 t.goto(path.as_uri()+'#c11',wait_until='domcontentloaded')
 def real():t.wait_for_function('()=>location.hash==="#"+rows[cur][0] && img.complete && img.naturalWidth===1672')
 def video():t.wait_for_function("()=>v.readyState>1&&Math.abs(v.currentTime-rows[cur][6]/24)<.043 && !v.seeking &&!seeking")
 real();assert t.locator('#counter').inner_text()=='084 / 215'
 t.screenshot(path=str(V/'qc'/(name+'.jpg')),type='jpeg',quality=85)
 for i in [0,1,-1]:
  t.locator('#assets button').nth(i).click()
  t.wait_for_function("()=>document.querySelector('#big').complete && by('big').naturalWidth")
  t.locator('#big').click()
  assert 'native' in t.locator('#holder').get_attribute('class')
  t.keyboard.press('Escape')
 for w,h in [(382,844),(852,969),(1600,920)]:
  t.set_viewport_size({'width':w,'height':h});assert t.evaluate('()=>document.body.scrollWidth<=innerWidth+2')
  results['sizes'].append(w)
  if w==382:t.screenshot(path=str(V/'qc'/(name+'-phone.jpg')),type='jpeg',quality=81)
 t.locator('#find').fill('G163')
 assert t.locator('#rail button').count()==1
 t.locator('#rail button').first.click();real()
 t.locator('#find').fill('')
 t.locator('#scene').select_option('s31')
 assert t.locator('#rail button').count()==7
 t.locator('#scene').select_option('')
 t.locator('#find').focus();t.locator('#find').blur();t.keyboard.press('ArrowRight');real()
 assert t.locator('#counter').inner_text()=='164 / 215'
 tests=t.locator('#modes button')
 for i in range(1,tests.count()):
  before=t.evaluate('()=>v.currentTime')
  tests.nth(i).click()
  t.wait_for_function("()=>v.readyState>1 && !v.seeking && !seeking")
  if i>1:
   after=t.evaluate('()=>v.currentTime')
   assert abs(before-after)<.069,(i,before,after)
   t.evaluate('()=>openShot(163)')
  video()
  dims=t.evaluate('()=>[mode,v.currentTime,v.videoWidth,v.videoHeight,v.duration,by("preview").href]')
  assert abs(dims[4]-18025/24)<.05,dims
  assert 'shot='in dims[-1] and 'scene=' in dims[-1]
  u=t.evaluate('()=>[cur,rows[cur][6]/24]');assert u[0]==163,u
  t.evaluate('()=>{v.muted=true;v.play()}')
  t.wait_for_function('time=>v.currentTime>time+.35',arg=dims[1])
  t.evaluate('()=>v.pause()');results['modes'].append(dims)
  print(tests.nth(i).inner_text(),dims[:5],flush=True)
 t.locator('#loop').click()
 t.wait_for_function('()=>single&&!v.paused')
 t.evaluate('()=>v.currentTime=(rows[cur][6]+rows[cur][7]-4)/24')
 t.wait_for_function('()=>cur===163 && v.currentTime-rows[cur][6]/24<.34')
 t.locator('#loop').click()
 tests.first.click();real()
 for lo in range(0,215,25):
  info=t.evaluate("""async ([p,q])=>{let a=0;for(let i=p;i<q;i++){
  show(i);await img.decode();if(img.naturalWidth!=1672||img.naturalHeight!=941 || by('counter').textContent.slice(0,3)!==pad(i+1)||!by('preview').href.includes('shot='+rows[i][4]))throw Error('镜号 '+i);
  if(by('assets').querySelectorAll('button').length!==rows[i][14].length)throw Error('附件 '+i);a+=rows[i][14].length
  }return a}""",[lo,min(lo+25,215)])
  results['assets']+=info;results['n']=min(lo+25,215)
  print(results['n'],results['assets'],flush=True)
 assert not results['issues'],results['issues']
 assert sha(path)==results['page']
 dump(V/'qc'/(name+'.json'),results)
 t.close();browser.close()
