from rimcasts import *
def url(p):return "/episode-preview?path="+rel(p)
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
  for n,pgpath in enumerate([p1,p2],1):
   saved=rd(pgpath/'preview.json')
   assert saved==rd(C/f'next{n}.json')
   pg.goto(base+url(pgpath)+'&v='+saved['editVersion'],wait_until='domcontentloaded')
   verify(pgpath)
   nav=pg.locator('[role=treeitem]').filter(has_text=saved['title'].split(' · ')[-1])
   print('navigation',n,nav.count(),[s[:67]for s in nav.all_inner_texts()[-3:]],flush=True)
   assert pg.locator('.ep-links a').filter(has_text=saved['navigation'][0]['label']).first.get_attribute('href')==saved['navigation'][0]['href']
   print('played',saved['editVersion'],len(saved['items']),len(saved['chapters']),flush=True)
  assert not errors,errors[:3]
  wr(C/'verified.json',results);print('OK',flush=True)
 except:
  print(errors[:5],pg.url,pg.locator('body').inner_text()[-230:],flush=True)
  pg.screenshot(path=str(C/'badui.jpg'));raise
 finally:b.close()
