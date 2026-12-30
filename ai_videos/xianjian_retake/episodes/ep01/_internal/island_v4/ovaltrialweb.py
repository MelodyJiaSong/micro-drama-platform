from ovalstory import *
import urllib.request
T=U/'single_wide';Y=E/'previews/ep03_grove_wide_take'
base='http://127.0.0.1:8766'
data=rd(Y/'preview.json');d=rd(T/'release.json')
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport=dict(width=1490,height=997),accept_downloads=True)
 p.set_default_timeout(16000)
 err=[];p.on('pageerror',lambda ex:err.append(str(ex)[:130]))
 p.on('response',lambda r:err.append(str(r.status)+' '+r.url[:162])if r.status>=400 and not any(x in r.url for x in ['favicon','filming.json'])else None)
 try:
  p.goto(base+d['page'],wait_until='domcontentloaded')
  p.locator('[role=treeitem]').filter(has=p.get_by_text(data['title'],exact=True)).last.click()
  p.wait_for_function("f=>{let v=document.querySelector('.ep-player video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=data['video'])
  v=p.locator('.ep-player video').first
  addr=v.evaluate('v=>v.currentSrc')
  with urllib.request.urlopen(urllib.request.Request(addr,headers={'Range':'bytes=1024-2047'}),timeout=10)as response:
   assert response.status==206 and response.read()==(T/'original.mp4').read_bytes()[1024:2048]
  play=v.evaluate("""async v=>{v.muted=true;await v.play();for(let j=0;j<60&&v.currentTime<.38;j++)await new Promise(r=>setTimeout(r,45));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount,v.videoWidth,v.videoHeight]}""")
  print(play,flush=True)
  assert play[0]>.24 and abs(play[1]-data['duration'])<.13 and play[2]>0 and play[4]>=720
  btn=p.locator('.ep-timeline button')
  assert btn.count()==len(data['items'])and p.locator('.ep-scene-timeline button').count()==len(data['chapters'])
  for j,shot in enumerate(data['items']):
   btn.nth(j).evaluate('b=>b.click()');v.evaluate('v=>v.pause()')
   p.wait_for_function("""([t,i])=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.13&&document.querySelectorAll('.ep-timeline button')[i]?.getAttribute('aria-current')==='step'}""",arg=[shot['t'],j])
   if j==len(data['items'])//2:p.screenshot(path=str(T/'playing.jpg'))
  v.evaluate("""async v=>{v.currentTime=v.duration-.52;await v.play()}""");p.wait_for_function("()=>document.querySelector('.ep-player video')?.ended")
  print('seek passed',btn.count(),flush=True)
  for j,row in enumerate(data['navigation']):
   p.goto(base+d['page'],wait_until='domcontentloaded')
   p.locator('.ep-links a').filter(has_text=row['label']).first.click()
   p.wait_for_function(["()=>[...document.querySelectorAll('.sr-reference img')].some(e=>e.naturalWidth===1280&&e.naturalHeight===720&&decodeURIComponent(e.currentSrc).includes('wide_K01.png'))","()=>document.querySelector('.sr-motion video')?.readyState>=2","()=>document.querySelector('.ep-player video')?.readyState>=2"][j])
  assert not err,err
  wr(T/'webtrial.json',dict(play=play,nav=True,items=len(data['items']),chapters=len(data['chapters']),range=True,ended=True,video=addr,sha=sha(Y/'preview.json'),errors=err));print('passed',d['page'])
 finally:
  p.screenshot(path=str(T/'result.jpg'));b.close()
