import json,sys,time,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
I=Path(__file__).resolve().parent;E=I.parent.parent;R=E.parents[3]
base='http://127.0.0.1:8766'
def run(b,k):
 root=E/'previews'/(k+'_v3');data=json.loads((root/'preview.json').read_text('utf8'));groups=data['seedance']['groups']
 t=b.new_page(viewport={'width':1500,'height':930});t.set_default_timeout(210000)
 start=time.monotonic()
 def report(*x):print(round(time.monotonic()-start,1),*x,flush=True)
 t.on('pageerror',lambda e:report('页面错误',str(e)[:390]))
 t.on('response',lambda r:report('访问',r.status,r.url[:172])if (r.status>=400 or '/api/'in r.url and 'media'not in r.url)else None)
 t.on('requestfailed',lambda r:report('未完成',r.failure,r.url[:96])if 'ABORTED'not in str(r.failure)else None)
 t.on('console',lambda c:report(c.type,c.text[:274])if c.type=='error'else None)
 url=base+'/episode-preview?path='+root.relative_to(R).as_posix()
 pivot=data['items'][28]['t']-.2;t.goto(url,wait_until='domcontentloaded');v=t.locator('.ep-player video').first
 for cnt in range(20):
  sd=t.evaluate("""()=>{const v=document.querySelector('.ep-player video');return [document.title,(document.body.innerText||'').substring(0,198),v?.currentSrc,v?.readyState,v?.error?.message]}""")
  report('载入',sd)
  if sd[3] and sd[3]>=2:break
  if cnt in (2,9,17):t.screenshot(path=str(I/'qc'/(k+'-Fcheck-load.jpg')))
  t.wait_for_timeout(8400)
 t.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2",timeout=25000)
 t.wait_for_timeout(1350);t.screenshot(path=str(I/'qc'/(k+'-Fcheck-start.png')));print(k,v.evaluate('v=>[v.duration,v.videoWidth,v.currentSrc]'),flush=True)
 assert abs(v.evaluate('v=>v.duration')-751.041667)<1/24
 assert v.evaluate('v=>v.videoWidth')==3840
 nav=t.locator('.ep-links a').all_inner_texts();print(nav,flush=True)
 assert '白模' in nav
 assert t.locator('.ep-seg').count()==215
 def click(label):t.get_by_role('button',name=label,exact=True).first.click()
 def wait(a):
  try:t.wait_for_function('a=>Math.abs(document.querySelector(".ep-player video").currentTime-a)<.3 && !document.querySelector(".ep-player video").seeking',arg=a,timeout=90000)
  except Exception:
   print('seek check',a,v.evaluate('v=>[v.currentTime,v.currentSrc,v.seeking,v.error?.message]'),flush=True)
   raise
 v.evaluate('(v,p)=>{v.pause();v.volume=.34;v.playbackRate=1.25;v.currentTime=p}',pivot);wait(pivot)
 click('Seedance 镜头与参考');assert v.evaluate('v=>v.paused');wait(pivot)
 v.evaluate('v=>v.play()');t.wait_for_function("()=>document.querySelector('.sd-select select')?.value=='G029'",timeout=90000)
 assert t.locator('.sd-select select').input_value()=='G029'
 click('几何走位');assert v.get_attribute('data-layer')=='geometry';assert not v.evaluate('v=>v.paused');click('电影预演')
 assert v.evaluate('v=>!v.paused && v.volume==.34 && v.playbackRate==1.25 && v.currentTime>0')
 v.evaluate('v=>v.pause()')
 for n in [0,3,80,110,176,202,214]:
  v.evaluate("v=>{v.playbackRate=1;v.addEventListener('seeked',()=>v.pause(),{once:true})}")
  t.locator('.ep-seg').nth(n).click();wait(data['items'][n]['t']);t.wait_for_function("n=>document.querySelectorAll('.ep-seg')[n]?.classList.contains('ep-on')",arg=n);v.evaluate('v=>v.pause()')
 click('Seedance 镜头与参考')
 from urllib.parse import urlparse,parse_qs
 ix=hashlib.sha256((root/'preview.json').read_bytes()).hexdigest()
 spans=[];success=[]
 for offset in [0,111,164,181,198,213]:
  if offset:
   t.goto('about:blank')
   t.goto(url+'&view=seedance',wait_until='domcontentloaded');t.locator('.sd-line').first.wait_for()
   t.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2",timeout=185000)
  spans.append([offset+1,min(offset+2,len(groups))])
  for n in range(offset,min(offset+2,len(groups))):
   g=groups[n];it=data['items'][n]
   if n%10==0:report('核对到',g['id'])
   assert g['shots'][0]['item']==n+1
   # Keep the default player behavior until its seek event, then pause for this inspection.
   v.evaluate("v=>{v.pause();v.playbackRate=1;v.addEventListener('seeked',()=>v.pause(),{once:true})}")
   t.locator('.sd-select select').select_option(g['id'])
   wait(it['t'])
   v.evaluate("v=>v.pause()")
   t.wait_for_function("n=>document.querySelectorAll('.ep-seg')[n]?.classList.contains('ep-on')",arg=n)
   txt='\n'.join(t.locator('.sd-text p').all_text_contents());assert txt==(R/g['promptPath']).read_text('utf8'),g['id']
   assert t.locator('.sd-line').first.inner_text()==g['shots'][0]['text']
   assert [i['tag']+' '+i['name']for i in g['inputs']]==t.locator('.sd-files button').evaluate_all('els=>els.map(x=>x.getAttribute("aria-label"))')
   assert t.locator('.sd-files img').count()==sum(r['kind']=='image'for r in g['inputs'])
   t.wait_for_function("()=>Array.from(document.querySelectorAll('.sd-files img')).every(el=>el.complete&&el.naturalWidth>0)")
   for dims,x in zip(t.locator('.sd-files img').evaluate_all('els=>els.map(x=>[x.naturalWidth,x.naturalHeight])'),[i for i in g['inputs']if i['kind']=='image'],strict=True):assert dims==[x['width'],x['height']],g['id']
   p=parse_qs(urlparse(t.url).query)
   assert p.get('scene')==[it['chapter']] and p.get('shot')==[it['shot']],p
   success.append(dict(group=g['id'],link=t.url,actual=v.evaluate("v=>v.currentTime"),target=it['t'],media=len(g['inputs'])))
   if n in (0,9,111,164,181,198,214):
    for idx in (0,1,-1):
     t.locator('.sd-files button').nth(idx).click()
     t.wait_for_function('()=>document.querySelector("dialog img")?.naturalWidth>0||document.querySelector("dialog video")?.currentTime>0')
     down=t.locator('dialog a[download]');assert down.count()==1
     u=down.evaluate('e=>e.href')
     query=parse_qs(urlparse(u).query)
     assert query['path']==[g['inputs'][idx]['path']],u
     click('关闭')
  cache=dict(check=ix,spans=spans,checked=success)
  (I/'qc'/(k+'-Fcheck-seeks.json')).write_text(json.dumps(cache,ensure_ascii=False,indent=1),'utf8')
 assert len(success)==12
 print('已对照',1,len(groups),flush=True);t.screenshot(path=str(I/'qc'/(k+'-Fcheck-references.png')))
 report('结尾')
 v.evaluate('v=>{v.currentTime=750.12;return v.play()}');t.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 if data['pairedPreview']:
  t.goto(url+'&view=geometry');t.wait_for_function("()=>document.querySelector('.ep-player video')?.dataset.layer=='geometry' && document.querySelector('.ep-player video').readyState>=2")
  v.evaluate('v=>v.currentTime=60');wait(60);t.screenshot(path=str(I/'qc'/(k+'-Fcheck-geometry.jpg')))
  t.goto(url+'&view=seedance');t.locator('.sd-line').first.wait_for()
 (I/'qc'/(k+'-Fcheck-browser.json')).write_text(json.dumps(dict(page=url,version=hashlib.sha256((root/'preview.json').read_bytes()).hexdigest(),groups=[g['group']for g in success],links=nav,spans=spans,clicked=[1,10,112,165,182,199,215],preview=data['sha256'],paired=data['pairedPreview']['sha256'],scope='播放、定位、切视图并保留状态、抽样提示词与文件项、部分附件弹窗、结尾及单独链接'),ensure_ascii=False,indent=1),'utf8')
 assert ix==hashlib.sha256((root/'preview.json').read_bytes()).hexdigest()
 print('OK',k,flush=True);t.close()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for k in sys.argv[1:]:run(b,k)
 b.close()