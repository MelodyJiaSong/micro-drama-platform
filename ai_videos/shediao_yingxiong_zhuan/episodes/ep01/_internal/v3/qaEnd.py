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
  if cnt in (2,9,17):t.screenshot(path=str(I/'qc'/(k+'-load.jpg')))
  t.wait_for_timeout(8400)
 t.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2",timeout=25000)
 t.wait_for_timeout(1350);t.screenshot(path=str(I/'qc'/(k+'-start.png')));print(k,v.evaluate('v=>[v.duration,v.videoWidth,v.currentSrc]'),flush=True)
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
 for n in [176,202,214]:
  t.locator('.ep-seg').nth(n).click();wait(data['items'][n]['t']);t.wait_for_function("n=>document.querySelectorAll('.ep-seg')[n]?.classList.contains('ep-on')",arg=n);v.evaluate('v=>v.pause()')
 click('Seedance 镜头与参考')
 import os
 offset=int(os.environ.get('EXAM_FROM','1'))-1
 if offset:
  assert k=='board' and offset==199 and hashlib.sha256((root/'preview.json').read_bytes()).hexdigest()=='9e61461c6c356e0f347e551a2143b5bbc689097be6a300701d214ce7b24f7be0'
  first=(I/'browserF.log').read_text('utf-8-sig')
  assert '核对到 G160'in first and 'seek check 596.041' in first
  second=(I/'browserTail.log').read_text('utf-8-sig')
  assert '核对到 G200' in second and 'seek check 697.041' in second
 for g in groups[offset:]:
  if int(g['id'][1:])%20==0:report('核对到',g['id'])
  report('跳镜',g['id'])
  v.evaluate("v=>{v.playbackRate=1;v.addEventListener('seeked',()=>v.pause(),{once:true})}")
  t.locator('.sd-select select').select_option(g['id'])
  wait(data['items'][g['shots'][0]['item']-1]['t'])
  v.evaluate("v=>v.pause()")
  txt='\n'.join(t.locator('.sd-text p').all_text_contents());assert txt==(R/g['promptPath']).read_text('utf8'),g['id']
  assert t.locator('.sd-files button').count()==len(g['inputs'])
 print('已对照',offset+1,len(groups),flush=True);t.screenshot(path=str(I/'qc'/(k+'-references.png')))
 for a in [0,-1]:
  report('附件',a)
  t.locator('.sd-files button').nth(a).click();t.wait_for_function('()=>document.querySelector("dialog img")?.naturalWidth>0||document.querySelector("dialog video")?.currentTime>0')
  assert t.locator('dialog a[download]').count()==1;click('关闭')
 report('结尾')
 v.evaluate('v=>{v.currentTime=750.12;return v.play()}');t.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 if data['pairedPreview']:
  t.goto(url+'&view=geometry');t.wait_for_function("()=>document.querySelector('.ep-player video')?.dataset.layer=='geometry' && document.querySelector('.ep-player video').readyState>=2")
  v.evaluate('v=>v.currentTime=60');wait(60);t.screenshot(path=str(I/'qc'/(k+'-geometry.jpg')))
  t.goto(url+'&view=seedance');t.locator('.sd-line').first.wait_for()
 (I/'qc'/(k+'-browser.json')).write_text(json.dumps(dict(page=url,version=hashlib.sha256((root/'preview.json').read_bytes()).hexdigest(),groups=[g['id']for g in groups],links=nav,spans=[['browserF.log',1,158],['browserTail.log',159,199],['browserEnd.log',200,215]] if offset else [[1,215]],preview=data['sha256'],paired=data['pairedPreview']['sha256'],scope='播放、定位、切视图并保留状态、全部提示词与文件项、首尾附件弹窗、结尾及单独链接'),ensure_ascii=False,indent=1),'utf8')
 print('OK',k,flush=True);t.close()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for k in sys.argv[1:]:run(b,k)
 b.close()