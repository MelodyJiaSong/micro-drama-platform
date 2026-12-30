from edition import *
from playwright.sync_api import sync_playwright
from urllib.parse import parse_qs,urlsplit
import sys
path=E/'精剪逐镜审看.html';tag=sys.argv[1];name='reader-'+tag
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
  show(i);await img.decode();if(![1671,1672].includes(img.naturalWidth)||img.naturalHeight!=941 || by('counter').textContent.slice(0,3)!==pad(i+1)||!by('preview').href.includes('shot='+rows[i][4]))throw Error('镜号 '+i);
  if(by('assets').querySelectorAll('button').length!==rows[i][14].length)throw Error('附件 '+i);a+=rows[i][14].length
  }return a}""",[lo,min(lo+25,215)])
  results['assets']+=info;results['n']=min(lo+25,215)
  print(results['n'],results['assets'],flush=True)
 t.evaluate("()=>show(0)")
 def showNotes():
  if not t.locator('#memo').is_visible():t.locator('details:has(#memo) summary').click()
 showNotes()
 t.locator('#memo').fill('本机临时审看测试 A')
 t.evaluate("()=>show(185)")
 t.locator('#memo').fill('本机临时审看测试 B')
 t.reload(wait_until='domcontentloaded');real();showNotes()
 t.locator('#nextNote').click()
 assert t.locator('#memo').input_value()=='本机临时审看测试 A'
 assert t.locator('#howmany').inner_text().startswith('2 ')
 with t.expect_download()as req:t.locator('#downloadNotes').click()
 note=Path(req.value.path()).read_text('utf-8-sig')
 assert note.count('本机临时审看测试')==2 and 's1 · st1' in note
 results['notes']=True
 t.locator('#memo').fill('')
 t.locator('#nextNote').click();t.locator('#memo').fill('')
 assert t.locator('#downloadNotes').is_disabled()
 results['beats']=0;results['words']=0
 for lo in range(0,215,19):
  info=t.evaluate("""async ([p,q])=>{
   let b=0,n=0;
   for(let i=p;i<q;i++){
    let r=rows[i];show(i);
    let all=by('moments').querySelectorAll('button');
    for(let j=0;j<r[16].length;j++){
     if(r[16].length>1){all[j].click();if(all[j].getAttribute('aria-current')!=='true')throw Error('选择切换'+i)}
     await img.decode();
     let item=r[16][j];
     if(img.naturalWidth!==item[4]||img.naturalHeight!==item[5]||img.src!==by('source').href||beat!==j||decodeURI(img.src).indexOf(item[2])<0)throw Error('节拍 '+i+' / '+j);
     b++
    }
    let rec=Array.from(by('lines').querySelectorAll('button'));if(rec.length!==r[17].length)throw Error('配音按钮 '+i)
    for(let j=0;j<rec.length;j++){
     solo.muted=true;let btn=rec[j];btn.click();
     let played=await new Promise(resolve=>{
      let handle=setTimeout(()=>resolve(false),7000);
      solo.addEventListener('playing',()=>{clearTimeout(handle);resolve(solo.currentSrc)},{once:true})
     })
     if(!played||decodeURI(played).indexOf(r[17][j][2])<0||btn.getAttribute('aria-pressed')!=='true')throw Error('审听 '+i+' '+j+' '+played);
     silence();n++
    }
   }
   return [b,n]
  }""",[lo,min(215,lo+19)])
  results['beats']+=info[0];results['words']+=info[1]
  print('核图试听',results['beats'],results['words'],flush=True)
 assert results['beats']==227 and results['words']==207
 assert not results['issues'],results['issues']
 assert sha(path)==results['page']
 dump(V/'qc'/(name+'.json'),results)
 t.close();browser.close()
