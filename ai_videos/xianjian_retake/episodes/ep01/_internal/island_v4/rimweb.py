from rimplay import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport={'width':1480,'height':955},accept_downloads=True);pg.set_default_timeout(20000)
 errors=[];results={}
 pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:147])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 def playback(v,d):
  test=v.evaluate("""async v=>{v.muted=true;v.currentTime=0;await v.play();for(let i=0;i<60&&v.currentTime<.36;i++)await new Promise(r=>setTimeout(r,80));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}""")
  print(test,flush=True)
  assert test[0]>.18 and abs(test[1]-d)<.06 and test[2]>0
  return test
 def verify(p):
  q=rd(p/'preview.json')
  pg.wait_for_function("""a=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(a)""",arg=q['video'])
  v=pg.locator('.ep-player video').first
  test=playback(v,q['duration'])
  tl=pg.locator('.ep-player .ep-timeline button')
  assert tl.count()==len(q['items']) and pg.locator('.ep-scene-timeline button').count()==len(q['chapters'])
  checked=[]
  for index,entry in enumerate(q['items']):
   tl.nth(index).evaluate('e=>e.click()')
   v.evaluate('v=>v.pause()')
   pg.wait_for_function("""args=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-args[0])<.35&&document.querySelectorAll('.ep-player .ep-timeline button')[args[1]].getAttribute('aria-current')=='step'}""",arg=[entry['t'],index])
   checked.append(index)
   if entry.get('id')=='i3':pg.screenshot(path=str(U/'screen.jpg'),type='jpeg')
  v.evaluate("""async v=>{v.muted=true;v.currentTime=v.duration-.72;await v.play()}""")
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  results[p.name]=dict(path=rel(p),sha=q.get('sha256'),count=len(q['items']),test=test,checked=checked)
 try:
  q=rd(page/'audio_preview.json')
  pg.goto(base+url(page),wait_until='domcontentloaded')
  node=pg.locator('[role=treeitem]').filter(has=pg.get_by_text(title,exact=True))
  try:
   node.last.wait_for(state='visible',timeout=47000);node.last.click()
   print('nav',pg.url,flush=True)
  except:
   print('nav miss',pg.locator('[role=treeitem]').count(),[s[:65]for s in pg.locator('[role=treeitem]').all_text_contents() if '林战' in s or '仙剑' in s][-12:],flush=True);raise
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
  pg.locator('.ep-links a').filter(has_text='故事板与模型参考').first.click()
  pg.wait_for_function("()=>document.querySelector('.sr-stage audio')?.readyState>=1")
  a=pg.locator('.sr-stage audio').first
  results['audio']=playback(a,q['duration'])
  assert 'audio=1' in pg.url
  images=[]
  for r in q['items']:
   at=(r['t']+r['end'])/2
   pg.locator('input.sr-time').fill(f'{at:.2f}'.rstrip('0').rstrip('.'))
   pg.wait_for_function("""p=>{let i=document.querySelector('.sr-picture img');return i?.complete&&i.naturalWidth>740&&decodeURIComponent(i.currentSrc).includes(p)}""",arg=r['image'])
   images.append(r['image'])
   if r['id'] in ['p3','y3','t1','v4','a1']:pg.screenshot(path=str(U/(r['id']+'.jpg')),type='jpeg')
  results['images']=images
  ref=pg.locator('.sr-views button').filter(has_text='模型参考').first
  ref.click()
  def imgs(r):
   expected=[x['path'] for x in r['referencePacks'][0]['images']]
   pg.wait_for_function('''ps=>{let v=Array.from(document.querySelectorAll(".sr-reference-grid img"));return v.length===ps.length&&v.every((i,j)=>i.complete&&i.naturalWidth>20&&decodeURIComponent(i.currentSrc).includes(ps[j]))}''',arg=expected)
  for r in q['items']:
   at=(r['t']+r['end'])/2
   pg.locator('input.sr-time').fill(f'{at:.2f}'.rstrip('0').rstrip('.'))
   imgs(r)
   if r['id'] in ['t1','v4']:
    pg.screenshot(path=str(U/('refs'+r['id']+'.jpg')),type='jpeg')
    pg.locator('.sr-reference-grid button').first.click()
    assert pg.locator('.sr-reference-grid button').count()==1
    pg.locator('.sr-reference-grid button').first.click()
    imgs(r)
  print('validated',len(images),'refs',flush=True)
  results['switch']=len(images)
  pg.locator('.sr-views button').filter(has_text='故事板').first.click()
  pg.wait_for_function('''()=>document.querySelector('.sr-picture img')?.complete''')
  assert abs(a.evaluate('a=>a.currentTime')-at)<.04
  for n,cap in enumerate(q['cues']):
   pg.locator('input.sr-time').fill(f"{(cap['t']+cap['end'])/2:.2f}".rstrip("0").rstrip("."))
   pg.wait_for_function("t=>document.querySelector('.sr-caption')?.textContent===t",arg=cap['text'])
   if n in [0,4,5]:pg.screenshot(path=str(U/('cap'+str(n)+'.jpg')),type='jpeg')
  results['cues']=len(q['cues']);print(len(images),len(q['cues']),flush=True)
  with pg.expect_download(timeout=18000)as dl:
   pg.get_by_text('下载分镜图和镜头表',exact=True).first.click()
  got=dl.value
  assert got.failure()is None and sha(got.path())==sha(page/q['downloads'][0]['file'])
  results['zip']=sha(got.path())
  with pg.expect_download(timeout=20000)as recorder:
   pg.get_by_text('下载本次实机池岸截图',exact=True).first.click()
  assert sha(recorder.value.path())==sha(page/q['downloads'][1]['file'])
  pg.locator('.ep-links a').filter(has_text='连续播放视频').first.click()
  verify(page)
  for target in q['navigation'][1:]:
   link=pg.locator('.ep-links a').filter(has_text=target['label']).first
   assert link.get_attribute('href')==target['href']
   link.click()
   pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=1")
   dest=R/target['href'].split('path=')[1];x=rd(dest/'preview.json')
   pg.wait_for_function("""a=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(a)""",arg=x['video'])
   results[dest.name]=[pg.url,pg.locator('.ep-player video').first.evaluate('v=>v.duration')]
   print(dest.name,results[dest.name][1],flush=True)
   pg.goto(base+url(page),wait_until='domcontentloaded')
   pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
  pg.locator('.ep-links a').filter(has_text='故事板与模型参考').first.click()
  pg.wait_for_function("()=>document.querySelector('.sr-stage audio')?.readyState>=1")
  pg.goto(base+url(page)+'&audio=1&view=references',wait_until='domcontentloaded')
  imgs(q['items'][0])
  assert not errors,errors[:4]
  wr(U/'browser.json',results);print('OK',flush=True)
 except:
  print(errors[:5],pg.url,pg.locator('body').inner_text()[-220:],flush=True);pg.screenshot(path=str(U/'webfail.jpg'));raise
 finally:b.close()
