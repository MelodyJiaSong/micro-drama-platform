from scout import *
d=I;save=wr;read=rd
def directory(k):return E/'previews/ep03_island_cut'
from playwright.sync_api import sync_playwright
base='http://localhost:8766'
out={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':950})
 pg.set_default_timeout(15000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:164]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:145])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 def wait(s):pg.wait_for_function('()=>'+s)
 def button(n):pg.get_by_role('button',name=n,exact=True).first.click()
 def checkplay(loc,q,key):
  data=loc.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<25&&v.currentTime<0.22;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
  assert data[1]>.1 and abs(q['duration']-data[0])<.06 and q[key] in data[2] and data[-1]>0,data
  return data
 for name in sys.argv[1:]:
  f=E/'previews'/name
  q=read(f/'preview.json');url=base+'/episode-preview?path='+rel(f)
  pg.goto(url,wait_until='domcontentloaded')
  wait('document.querySelector(".ep-player video")?.readyState>=2')
  v=pg.locator('.ep-player video').first
  out[f.name]=checkplay(v,q,'video');links=pg.locator('.ep-player .ep-timeline button')
  assert links.count()==len(q['items'])
  changes=v.evaluate("""async(v,ts)=>{
 let failures=[],loaded=v.currentSrc,reloads=[];
 for(let i=0;i<ts.length;i++){
   const get=()=>document.querySelector('.ep-player video'), buttons=()=>document.querySelectorAll('.ep-player .ep-timeline button');
   let ok=false;
   for(let j=0;j<3;j++){
    const vid=get();
    if(loaded!==vid.currentSrc){reloads.push([i,j]);loaded=vid.currentSrc}
    buttons()[i].click();vid.pause();
    const start=performance.now();
    while(performance.now()-start<6500){
     const x=get();
     if(x && x.readyState>=2 && !x.seeking && Math.abs(x.currentTime-ts[i])<.46 && buttons()[i]?.getAttribute('aria-current')==='step'){ok=true;x.pause();break}
     if(x&&x.readyState>=2&&x.currentSrc!==loaded)break;
     await new Promise(r=>setTimeout(r,12));
    }
    if(ok)break;
   }
   if(!ok)failures.push(i)
 }
 return {failures,reloads}
}""",[item['t']for item in q['items']])
  print('events',changes,flush=True)
  assert not changes['failures']
  print('seek',name,len(q['items']),flush=True)
  for mark in [q['duration']*.33,q['duration']-.95]:
   v.evaluate('''async (v,t)=>{v.pause();v.currentTime=t;await new Promise(r=>v.addEventListener("seeked",r,{once:true}));await v.play()}''',mark)
   pg.wait_for_function('t=>document.querySelector(".ep-player video").currentTime>t+.63',arg=mark)
   v.evaluate('v=>v.pause()')
  print('cross-links',pg.locator('.ep-links a').evaluate_all('links=>links.map(a=>a.getAttribute("href"))'),flush=True)

  print('movie',f.name,links.count(),flush=True)
 print('errors',errors[:3]);save(d/('browse_'+sys.argv[1]+'.json'),dict(checked=out,errors=errors));assert not errors
 br.close()
