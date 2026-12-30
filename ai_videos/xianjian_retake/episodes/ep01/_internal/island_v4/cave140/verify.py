from cut import *
from playwright.sync_api import sync_playwright
import numpy as np
results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--mute-audio'])
 page=b.new_page(viewport={'width':1440,'height':960})
 page.set_default_timeout(15000)
 for key in ['ep03_lotus_take140','ep03_cave140']:
  q=p/key;z=read(q/'preview.json');assert sha(z['video'])==z['sha256']
  url='http://127.0.0.1:8766/episode-preview?path='+q.as_posix()+'&v='+z['editVersion']
  assert page.goto(url,wait_until='domcontentloaded').ok
  v=page.locator('.ep-player video').first;v.wait_for(state='attached')
  page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle())
  info=v.evaluate('v=>[v.duration,v.videoWidth,v.videoHeight,decodeURIComponent(v.currentSrc)]')
  print(key,info,flush=True)
  assert z['video'] in info[-1] and abs(info[0]-z['duration'])<.15
  segs=page.locator('.ep-seg');assert segs.count()==len(z['items'])
  assert all(Path(x['image']).is_file()for x in z['items'])
  xlist=[0]+[j for j,x in enumerate(z['items']) if x['t'] in [a['t']for a in z['chapters'][1:]] or any(t in x['title']for t in ['第8响','正读','被弹回','条件求药','仙灵洞天'])]+[len(z['items'])-1]
  tested=[]
  for j in xlist:
   x=z['items'][j];seg=segs.nth(j);seg.click()
   page.wait_for_function('e=>e.classList.contains("ep-on")',arg=seg.element_handle())
   t=v.evaluate('v=>{v.pause();return v.currentTime}');assert abs(t-x['t'])<.25,(j,t,x['t'])
   v.evaluate('v=>v.play()');page.wait_for_function('v=>v.currentTime>'+str(t+.05),arg=v.element_handle());v.evaluate('v=>v.pause()')
   tested.append([x['key'],t])
  page.screenshot(path=str(w/(key+'.jpg')))
  results[key]=dict(url=url,streams=info,clicks=tested)
  print(tested,flush=True)
 b.close()
dump(w/'playback.json',results)
for key in results:
 z=read(p/key/'preview.json');a=sp.check_output(['ffmpeg','-v','error','-i',z['video'],'-vn','-ac','1','-ar','12000','-f','s16le','-'])
 audio=np.frombuffer(a,np.int16).astype(float)
 print(key,len(audio)/12000,20*np.log10(np.std(audio)/32768))
 assert abs(len(audio)/12000-z['duration'])<.18
 cap=cv2.VideoCapture(z['video']);frames=round(cap.get(7));fps=cap.get(5);print(frames,fps)
 assert abs(frames/fps-z['duration'])<.12
 cap.release()

