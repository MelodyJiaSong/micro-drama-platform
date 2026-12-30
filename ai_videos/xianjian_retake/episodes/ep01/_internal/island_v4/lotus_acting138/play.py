from inventory import *
from playwright.sync_api import sync_playwright
urls={'138':read(u/'links.json')}
results={}
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--mute-audio'])
 page=b.new_page(viewport={'width':1418,'height':890});page.set_default_timeout(22000)
 def pause_load(url,expected,kind='video'):
  assert page.goto(url,wait_until='domcontentloaded').ok
  v=page.locator('.ep-player '+kind).first;v.wait_for(state='attached')
  page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle())
  page.wait_for_load_state('load')
  page.wait_for_timeout(420)
  st=v.evaluate('v=>{v.pause();return [decodeURIComponent(v.currentSrc),v.duration,v.currentTime,v.videoWidth,v.videoHeight]}')
  assert expected[kind]in st[0] and abs(st[1]-expected['duration'])<.18,st
  assert page.locator('.ep-seg').count()==len(expected['items'])
  if kind=='video':assert st[3:]==[1280,720]
  return v,st[2]
 def play(v):
  v.evaluate('async v=>{v.muted=true;v.dataset.checkstart=String(v.currentTime);await v.play();return true}')
  page.wait_for_function('v=>!v.paused && v.readyState>=2 && v.currentTime>Number(v.dataset.checkstart)+0.05',arg=v.element_handle())
  page.wait_for_timeout(120)
  return v.evaluate('v=>{v.pause();return v.currentTime}')
 def go(v,ix,meta):
  seg=page.locator('.ep-seg').nth(ix)
  seg.click()
  page.wait_for_function("v=>v.classList.contains('ep-on')",arg=seg.element_handle())
  page.wait_for_timeout(92)
  t=v.evaluate('v=>{v.pause();return v.currentTime}');it=meta['items'][ix]
  assert it['t']-.04<=t<it['end'],(ix,t,it['t'])
  return round(t,3)

 for m in ['138']:
  url=urls[m];q=p/'ep03_lotus_take138'; z=read(q/'preview.json');aud=read(q/'audio_preview.json')
  results[m]={}
  v,t=pause_load(url['full'],z)
  print(m,'first',t,flush=True)
  assert t<.8 and play(v)>t
  v,t=pause_load(url['points']['35'],z)
  assert loc(35)/24-.05<=t<loc(37)/24,(t,url['points']['35'])
  assert page.locator('.ep-seg').nth(R[35]['index']-1).evaluate("e=>e.classList.contains('ep-on')")
  v.evaluate('v=>{v.muted=true;v.volume=.43;v.playbackRate=1.25;v.play();return true}')
  page.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
  page.wait_for_function(f'v=>v.currentTime>={loc(37)/24+.16} && !v.paused',arg=v.element_handle())
  v.evaluate('v=>v.pause()')
  page.wait_for_timeout(240)
  key=page.locator('.sd-select select').first.input_value()
  assert key=='S36-G01-2',key
  now=v.evaluate('v=>[v.currentTime,v.paused,v.volume,v.playbackRate]')
  assert now[2:]==[.43,1.25],now
  page.get_by_role('button',name='完整预览',exact=True).click()
  assert v.evaluate('v=>[v.currentTime,v.paused,v.volume,v.playbackRate]')==now
  print(m,'join',key,now,flush=True)
  results[m]['join']=dict(time=t,after=key,player=now)
  results[m]['jumps']={str(idx+1):go(v,idx,z) for idx in range(len(z['items']))}
  v.evaluate('v=>{v.muted=true;v.playbackRate=2;v.play();return true}')
  page.wait_for_function('v=>v.ended',arg=v.element_handle())
  v,t=pause_load(url['audio'],aud,'audio')
  assert t<.8 and play(v)>t
  results[m]['audio']={str(idx+1):go(v,idx,aud)for idx in range(len(aud['items']))}
  print(m,'audio',results[m]['audio'],flush=True)
  write(u/'playback.json',results)
 b.close()
