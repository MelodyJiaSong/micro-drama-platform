"""播放器实时时钟验证。保留加载、回调、缓冲、丢帧与播放时长。全程静音，不改播放器倍速。"""
from edition import *
import time,sys
from playwright.sync_api import sync_playwright
from masterK import title,pair,fp
def measure(k,kind,suffix):
 offline=(kind=='page')
 filename=fp(k) if offline else pair(k)
 path=E/'精剪逐镜审看.html'
 dest=V/'qc'/(k+'-K-'+kind+'-'+suffix+'.json')
 assert not dest.exists(),dest
 url=path.as_uri()+'#a01' if offline else 'http://127.0.0.1:8766/episode-preview?path='+rel(title(k))
 css='video#video' if offline else '.ep-player video'
 d=dict(sha256=sha(filename),media=rel(filename),kind=kind,env='Edge headless. 本机一倍速。静音，保留原声轨。',url=url,events=[],response=[],exceptions=[])
 if offline:d['html']=sha(path)
 else:d['page']=sha(title(k)/'preview.json')
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
  pg=b.new_page(viewport={'width':1544,'height':933})
  pg.set_default_timeout(152000)
  t=time.perf_counter()
  def sample(res):
   if res.request.resource_type=='media'and '.mp4'in res.url:
    d['response'].append([round(time.perf_counter()-t,3),res.status,res.headers.get('content-length'),res.headers.get('content-range'),res.url.split('ep01')[-1]])
  pg.on('response',sample)
  pg.on('pageerror',lambda error:d['exceptions'].append(str(error)))
  pg.goto(url,wait_until='domcontentloaded')
  if offline:
   j=pg.evaluate("file=>data.clips.findIndex(x=>x[1].endsWith(file))",filename.name)
   assert j>=0
   pg.evaluate("j=>choose(j)",j)
  pg.wait_for_function("s=>document.querySelector(s)?.readyState>=2",arg=css)
  video=pg.locator(css).first
  video.evaluate("v=>{v.muted=true;v.pause();if(v.currentTime>.01)v.currentTime=0}")
  pg.wait_for_function("s=>!document.querySelector(s).seeking",arg=css)
  d['startup_s']=time.perf_counter()-t
  pg.evaluate("""s=>{
   const v=document.querySelector(s),quality=()=>v.getVideoPlaybackQuality()
   let stat=window.rtReview={marks:[],waits:[],frames:0,errors:[],start:performance.now(),maxGap:0,mediaGap:0,rate:v.playbackRate}
   let last=0,media=0
   let span=()=>[performance.now()-stat.start,v.currentTime,quality().droppedVideoFrames,v.readyState,v.buffered.length?v.buffered.end(v.buffered.length-1):null]
   const tick=(t,f)=>{
    if(last)stat.maxGap=Math.max(stat.maxGap,t-last)
    if(media)stat.mediaGap=Math.max(stat.mediaGap,f.mediaTime-media)
    if(stat.frames++%72===0)stat.marks.push(span())
    last=t;media=f.mediaTime
    if(!v.ended)v.requestVideoFrameCallback(tick)
   }
   for(let k of ['waiting','playing','stalled','pause','ratechange','error','ended']){
    v.addEventListener(k,()=>{if(k==='playing'&&!stat.began)stat.began=performance.now()
     if(k==='ended'||k==='error')stat.done=performance.now()
     stat.waits.push([k,...span()])})}
   v.requestVideoFrameCallback(tick);v.play().catch(e=>stat.errors.push(String(e)))
   window.rtOutput=()=>({...stat,elapsed:(stat.done||performance.now())-stat.began,width:v.videoWidth,height:v.videoHeight,duration:v.duration,at:v.currentTime,source:v.currentSrc,ended:v.ended,quality:quality().toJSON?.()||[quality().totalVideoFrames,quality().droppedVideoFrames,quality().corruptedVideoFrames]})
  }""",css)
  while time.perf_counter()-t<1010:
   try:pg.wait_for_function("()=>rtReview.done||rtReview.errors.length",timeout=62000)
   except Exception:pass
   d.update(pg.evaluate("()=>rtOutput()"))
   print('走时',k,round(d['elapsed']*.001,2),round(d['at'],2),d['frames'],[q[0]for q in d['waits']].count('waiting'),flush=True)
   if d.get('done') or d['errors']:break
  if offline:d['last']=pg.evaluate('()=>rows[cur][0]')
  else:d['last']=pg.locator('.ep-seg.ep-on').count()
  b.close()
  d['drift']=d['elapsed']*.001-d['duration']
  d['pass']=d['ended']and d['rate']==1 and abs(d['drift'])<.8 and abs(d['duration']-18025/24)<1e-4 and not d['errors'] and not d['exceptions']
  dump(dest,d)
  print('1×',round(d['drift'],4),d['pass'],d['quality'],d['last'])
  assert d['pass']
if __name__=='__main__':measure(*sys.argv[1:])
