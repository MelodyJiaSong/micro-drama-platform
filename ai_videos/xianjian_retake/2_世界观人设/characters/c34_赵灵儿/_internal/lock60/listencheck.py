from publish import *
from playwright.sync_api import sync_playwright
with sync_playwright()as rt:
 br=rt.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 pg=br.new_page(viewport={'width':1400,'height':960})
 for n in (3,4):
  pg.goto(host+link(n),wait_until='domcontentloaded')
  pg.wait_for_function("()=>document.querySelector('.sr-picture img')?.naturalWidth>0")
  f=read(new(n)/'audio_preview.json')
  cue=next(q for q in f['cues'] if q.get('castId')=='c34'and q['chapter']==('s40'if n==3 else 's44'))
  t=max(cue['t']+.3,read(w/f'uses{n}.json')[0][2]+.07)
  peak=pg.locator('audio').first.evaluate("""async (a,t)=>{const ctx=new AudioContext();const src=ctx.createMediaElementSource(a);const an=ctx.createAnalyser();src.connect(an);const silent=ctx.createGain();silent.gain.value=0;an.connect(silent);silent.connect(ctx.destination);await ctx.resume();a.currentTime=t;await a.play();let m=0,buf=new Float32Array(an.fftSize);for(let i=0;i<20;i++){await new Promise(r=>setTimeout(r,40));an.getFloatTimeDomainData(buf);m=Math.max(m,...buf)}a.pause();return [m,a.currentTime,a.volume,a.muted]}""",t)
  print(n,t,peak,flush=True)
  assert peak[0]>.005 and peak[2]>0 and not peak[3]
  pg.screenshot(path=str(w/f'playing{n}.jpg'))
  save(w/f'audio{n}.json',dict(t=t,peak=peak,subtitle=cue['text']))
 br.close()
