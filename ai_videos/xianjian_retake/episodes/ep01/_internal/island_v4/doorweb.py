from tidepublish import *
Y=I/'threshold_repair'
from crosspublish import paths,labels
from playwright.sync_api import sync_playwright
base='http://localhost:8766'
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':920});pg.set_default_timeout(30000)
 errors=[];results=[]
 pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:147])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 for n,d in enumerate(paths[:1],1):
  q=rd(d/'preview.json')
  if n==1:pg.goto(base+url(d),wait_until='domcontentloaded')
  else:
   lnk=pg.locator('.ep-links a').filter(has_text='下一集').first
   assert lnk.get_attribute('href')==url(d)
   lnk.click()
  pg.wait_for_function("""titles=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(titles)""",arg=q['video'])
  v=pg.locator('.ep-player video').first
  play=v.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<45&&v.currentTime<.32;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount,decodeURIComponent(v.currentSrc)]}""")
  print(n,'play',play,flush=True)
  assert play[0]>.18 and abs(play[1]-q['duration'])<.05 and play[2]>0 and q['video']in play[3]
  tl=pg.locator('.ep-player .ep-timeline button')
  assert tl.count()==len(q['items'])and pg.locator('.ep-scene-timeline button').count()==len(q['chapters'])
  if n>1:assert pg.locator('.ep-links a').filter(has_text='上一集').first.get_attribute('href')==url(paths[n-2])
  pg.screenshot(path=str(Y/f'ep{n}.jpg'),type='jpeg')
  need=[0,len(q['items'])//2,len(q['items'])-1]
  if n==1:need.extend([18,19,20,21,49,50,51,52,67,70,71,72,73,74,75,98,99,100,101]);need.append(next(j for j,t in enumerate(q['items']) if t['shot']=='s4_st17'))
  if n==2:need.extend([56,57,86,87,89,92,93,94])
  if n==3:need.extend([1,3,4])
  seen=[]
  for j in sorted(set(need)):
   t=q['items'][j]['t']
   tl.nth(j).evaluate('b=>b.click()')
   v.evaluate('v=>v.pause()')
   pg.wait_for_function("""x=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-x[0])<.45&&document.querySelectorAll('.ep-player .ep-timeline button')[x[1]].getAttribute('aria-current')=='step'}""",arg=[t,j])
   seen.append([j,t,v.evaluate('v=>v.currentTime')])
   print(n,'seek',j,t,flush=True)
  v.evaluate("""async v=>{v.muted=true;v.currentTime=v.duration-.92;await v.play()}""")
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  nd=pg.locator('[role=treeitem]').filter(has_text=f'第 {n} 集 · '+labels[n-1]+' · 正片').count()
  print(n,'nav entries',nd,'ended',flush=True)
  results.append(dict(path=rel(d),movie=q['sha256'],play=play,seeks=seen,marks=tl.count(),end=True,nav=nd))
  save(Y/'browser.json',dict(results=results,errors=errors))
 print('errors',errors[:3]);assert not errors
 br.close()

