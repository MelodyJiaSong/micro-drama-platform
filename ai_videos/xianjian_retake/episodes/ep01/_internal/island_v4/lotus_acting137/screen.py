from inventory import *
from playwright.sync_api import sync_playwright
links={'137':read(u/'links.json')}
ctx={}
with sync_playwright() as pw:
 for m in ['137']:
  q=p/'ep03_lotus_take137';rec=read(q/'preview.json')
  browser=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--mute-audio'])
  page=browser.new_page(viewport={'width':1376,'height':888});page.set_default_timeout(22000)
  assert page.goto(links[m]['full'],wait_until='domcontentloaded').ok
  v=page.locator('.ep-player video').first
  v.wait_for(state='attached');page.wait_for_function('v=>v.readyState>=2',arg=v.element_handle())
  init=v.evaluate('''async v=>{
    v.pause();v.currentTime=0;v.playbackRate=1;
    window.check={fail:[],waits:[],times:[],ends:[],segments:[],samples:[],peak:0};
    for(let ev of ["error","stalled","abort"])v.addEventListener(ev,()=>check.fail.push([ev,v.currentTime]));
    v.addEventListener('waiting',()=>check.waits.push(v.currentTime));
    v.addEventListener('ended',()=>check.ends.push(v.currentTime));
    let ac=new AudioContext(); await ac.resume(); let src=ac.createMediaElementSource(v),an=ac.createAnalyser();an.fftSize=2048;src.connect(an);an.connect(ac.destination);
    let samples=new Float32Array(an.fftSize),last=-1;
    window.watch=setInterval(()=>{if(v.paused||v.ended)return;let ix=Array.from(document.querySelectorAll('.ep-seg')).findIndex(el=>el.classList.contains('ep-on'));
       if(ix!==last){check.segments.push([ix,v.currentTime]);last=ix;}
       an.getFloatTimeDomainData(samples);let rms=Math.sqrt(samples.reduce((s,n)=>s+n*n,0)/samples.length);check.peak=Math.max(rms,check.peak);
       if(v.currentTime>60&&v.currentTime<69)check.samples.push([v.currentTime,rms]);
       if(!check.times.length||v.currentTime>check.times[check.times.length-1][0]+1)check.times.push([v.currentTime,rms]);
    },60);await v.play();return [decodeURIComponent(v.currentSrc),v.duration,v.videoWidth,v.videoHeight,ac.state]}''')
  assert rec['video'] in init[0] and init[-1]=='running'
  print('playing',m,init[1:],flush=True)
  ctx[m]=(browser,page,v,rec,init,q)
 for m,(browser,page,v,rec,init,q) in ctx.items():
  page.wait_for_function('v=>v.ended || v.error',arg=v.element_handle(),timeout=205000)
  state=v.evaluate('''v=>{clearInterval(watch);let q=v.getVideoPlaybackQuality();return {...check,time:v.currentTime,ended:v.ended,err:v.error?.message,frames:q.totalVideoFrames,drops:q.droppedVideoFrames}}''')
  state.update(url=links[m]['full'],init=init,sha=rec['sha256'],source=sha(q/'preview.json'))
  write(u/'screen.json',state)
  print('end',m,state['time'],state['frames'],state['drops'],state['peak'],len(state['segments']),state['fail'],flush=True)
  assert state['ended']and abs(state['time']-rec['duration'])<.02 and not state['fail'] and state['peak']>.02 and len(state['samples'])>30
  assert [n[0]for n in state['segments']if n[0]>=0]==list(range(len(rec['items']))),state['segments']
  browser.close()
