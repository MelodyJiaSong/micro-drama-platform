from pass6 import *
k6=int(sys.argv[1]);pages=sid6(k6);out=lambda sid:target(k6,sid);b=dat(k6)
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
done={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome');pg=br.new_page(viewport={'width':1440,'height':950})
 pg.set_default_timeout(12000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:150]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:153])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 def button(n):pg.get_by_role('button',name=n,exact=True).first.click()
 try:
  for sid in pages:
   f=out(sid);q=read(f/'audio_preview.json');url=base+'/episode-preview?path='+rel(f)+'&audio=1'
   pg.goto(url,wait_until='domcontentloaded')
   pg.wait_for_function('()=>document.querySelector(".sr-picture img")?.naturalWidth>0')
   loc=pg.locator('audio').first
   data=loc.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<25&&v.currentTime<0.22;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
   assert data[1]>.1 and abs(q['duration']-data[0])<.06 and q['audio'] in data[2] and data[-1]>0,data
   def seek(t):loc.evaluate('(v,t)=>{v.currentTime=t}',t+.115)
   def view(x):
    seek(x['t'])
    pg.wait_for_function('v=>decodeURIComponent(document.querySelector(".sr-picture img")?.src??"").includes(v)&&document.querySelector(".sr-picture img").naturalWidth>0',arg=x['image'])
   stills=[x for i in q['items']for x in i['frames']]
   for x in stills:
    view(x)
   if sid==main6(k6):pg.screenshot(path=str(b/'market_final.jpg'))
   button('模型参考')
   for i in q['items']:
    seek(i['t'])
    paths=[j['path']for j in i['referencePacks'][0]['images']]
    pg.wait_for_function("""a=>{let x=Array.from(document.querySelectorAll('.sr-reference-grid img'));return a.length===x.length&&a.every(p=>x.some(i=>i.naturalWidth>0&&decodeURIComponent(i.src).includes(p)))}""",arg=paths)
   if sid==main6(k6):pg.screenshot(path=str(b/'model_final.jpg'))
   button('故事板');view(stills[0])
   r=pg.request.get(base+'/api/media?path='+rel(f/'review.zip'),headers={'Range':'bytes=0-3'})
   assert r.ok and r.body()[:2]==b'PK'
   done[sid]=dict(url=url,duration=data[0],frames=len(stills),refs=len(q['items']),archive=r.status,signature=sha(f/'audio_preview.json'))
   print(sid,len(stills),len(q['items']),r.status,flush=True)
  assert not errors,errors[:3]
  save(b/'webchecked.json',dict(pages=done,errors=errors,at=stamp()))
 except Exception:
  print('failed',sid,str(loc.evaluate('v=>v.currentTime')),str(pg.locator('.sr-reference-grid img').evaluate_all('a=>a.map(x=>decodeURIComponent(x.src))'))[:290],errors[:3])
  pg.screenshot(path=str(b/'failed5.jpg'));raise
 finally:br.close()
