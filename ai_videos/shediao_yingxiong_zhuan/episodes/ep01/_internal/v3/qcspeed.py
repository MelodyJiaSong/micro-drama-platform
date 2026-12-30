"""播放计时。真实本机浏览器 1 倍速，回调不代表显示器或其它设备的硬件帧率。"""
from edition import *
from playwright.sync_api import sync_playwright
import time
def run(p,out):
 path=V/p;receipt=V/'qc'/out
 with sync_playwright()as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
  pg=browser.new_page(viewport={'width':1600,'height':940});pg.set_default_timeout(90000)
  pg.goto(path.as_uri())
  pg.wait_for_function("()=>document.querySelector('video')?.readyState>=1")
  pg.evaluate("()=>{const v=document.querySelector('video');v.muted=true;v.pause();v.currentTime=0}")
  pg.wait_for_function("()=>!document.querySelector('video').seeking")
  status=pg.evaluate("""async()=>{let v=document.querySelector('video');
  let tick=0,stalls=[],cnt=0,events=[],gap=0,gap2=0,last=0,presented=0;
  let t0=performance.now(),f=0;let frame=(t,x)=>{
    if(last)gap=Math.max(gap,t-last);if(f)gap2=Math.max(gap2,x.mediaTime-f);last=t;f=x.mediaTime;
    if((cnt++%24)===0)events.push([t-t0,f,x.presentedFrames]);presented=x.presentedFrames;
    if(!v.ended)v.requestVideoFrameCallback(frame)};
  let done=new Promise(r=>{v.addEventListener('ended',r,{once:true});v.addEventListener('error',r,{once:true});setTimeout(r,91000)});
  v.addEventListener('waiting',()=>stalls.push([v.currentTime,performance.now()-t0]));
  v.requestVideoFrameCallback(frame);
  await v.play();let start=performance.now();
  await done;let end=performance.now();
  let q=v.getVideoPlaybackQuality();
  return {rate:v.playbackRate,events,stalls,duration:v.duration,elapsed_ms:end-start,startup_ms:start-t0,playhead:v.currentTime,error:v.error?.code||0,ended:v.ended,frames:q.totalVideoFrames,dropped:q.droppedVideoFrames,damaged:q.corruptedVideoFrames,callbacks:cnt,presented,last,gap,gap2}
  }""")
  status['sha256']=sha(path);status['input']=rel(path);status['measurement']='Edge headless default flags, muted, requestVideoFrameCallback, elapsed including media stalls, excluding loading. No synthetic timers.'
  dump(receipt,status)
  print({k:v for k,v in status.items()if k not in ('events','measurement')})
  browser.close()
  assert not status['error']and status['ended'] and status['rate']==1
if __name__=='__main__':run(*sys.argv[1:])
