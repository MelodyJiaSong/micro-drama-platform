from broadpublish import *
from watchwind import U as L
O=L
from playwright.sync_api import sync_playwright
base='http://localhost:8766'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport={'width':1540,'height':980});pg.set_default_timeout(17500)
 errors=[];results=[]
 pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:147])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 def verify(p,times):
  q=rd(p/'preview.json')
  pg.wait_for_function("""a=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(a)""",arg=q['video'])
  v=pg.locator('.ep-player video').first
  test=v.evaluate("""async v=>{v.muted=true;v.currentTime=0;await v.play();for(let i=0;i<60&&v.currentTime<.36;i++)await new Promise(r=>setTimeout(r,80));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}""")
  print(p.name,test,flush=True)
  assert test[0]>.18 and abs(test[1]-q['duration'])<.05 and ((test[2]>0) if p!=cleanpath else (test[2]==0))
  tl=pg.locator('.ep-player .ep-timeline button')
  assert tl.count()==len(q['items']) and pg.locator('.ep-scene-timeline button').count()==len(q['chapters'])
  checked=[]
  for t in times:
   index=next(j for j,x in enumerate(q['items'])if x['t']<=t<x['end'])
   entry=q['items'][index]
   tl.nth(index).evaluate('e=>e.click()')
   v.evaluate('v=>v.pause()')
   pg.wait_for_function("""args=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-args[0])<.35&&document.querySelectorAll('.ep-player .ep-timeline button')[args[1]].getAttribute('aria-current')=='step'}""",arg=[entry['t'],index])
   checked.append(index)
   if t in [59,4.9]:pg.screenshot(path=str(O/(p.name+'.jpg')),type='jpeg')
  v.evaluate("""async v=>{v.muted=true;v.currentTime=v.duration-.72;await v.play()}""")
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  results.append(dict(path=rel(p),sha=q['sha256'],count=len(q['items']),test=test,checked=checked))
 try:
  pg.goto(base+url(tpath),wait_until='domcontentloaded')
  verify(tpath,[0,5,11,14,19,22,26.5,30,32.5,34,36,40.6,45,49.1,53,59,64,72,82,90,97,99.5,102,104])
  ref=pg.locator('.ep-links a').filter(has_text='看无声动作参考').first
  assert ref.get_attribute('href')==url(cleanpath)
  ref.click();verify(cleanpath,[0,4,16,23,30,39,50,58])
  pg.locator('.ep-links a').filter(has_text='回到有声动作预演').first.click()
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.duration>104")
  link=pg.locator('.ep-links a').filter(has_text='实机原声').first
  assert link.get_attribute('href')==url(epath)
  link.click();verify(epath,[0,2,4.9,6.9])
  pg.locator('.ep-links a').filter(has_text='回到新版登岛').first.click()
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.duration>104")
  for pp,ti in [(tpath,reviewtitle),(cleanpath,cleantitle),(epath,rawtitle)]:
   pg.goto(base+url(pp),wait_until='domcontentloaded')
   pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
   node=pg.locator('[role=treeitem]').filter(has=pg.get_by_text(ti,exact=True))
   node.last.wait_for(state='visible',timeout=8000)
   print('tree',ti,node.count(),flush=True)
   if not node.count():print(pg.locator('[role=treeitem]').all_text_contents()[-16:],flush=True)
   assert node.count()>=1
   node.last.click()
   pg.wait_for_function('''a=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(a)''',arg=rd(pp/'preview.json')['video'])
   assert pg.url.endswith(url(pp)) or rel(pp) in pg.url.replace('%2F','/')

  assert not errors,errors
 finally:
  pg.screenshot(path=str(O/'web.jpg'),type='jpeg')
  save(O/'web.json',dict(errors=errors,results=results));b.close()
