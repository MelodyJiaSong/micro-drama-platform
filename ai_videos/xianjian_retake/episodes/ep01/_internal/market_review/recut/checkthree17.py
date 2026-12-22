from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
rd=Path(__file__).resolve().parent;out=rd/'touch17';out.mkdir(exist_ok=True)
base='http://127.0.0.1:8766';path='ai_videos/xianjian_retake/episodes/ep01/previews/ep03_arc_v4'
url=base+'/episode-preview?path='+path+'&audio=1'
data=Path(path)/'audio_preview.json';o=json.loads(data.read_text('utf8'))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
items=o['items'];ch=o['chapters'];errors=[]
assert all(Path(t['image']).is_file() and abs(t['end']-y['t'])<.01 for t,y in zip(items,items[1:]+[dict(t=o['duration'])]))
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':950});pg.set_default_timeout(8500)
 pg.on('pageerror',lambda e:errors.append(str(e)[:184]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:155])if r.status>=400 and 'filming.json'not in r.url and 'favicon'not in r.url else None)
 pg.goto(url,wait_until='domcontentloaded');pg.wait_for_function('()=>document.querySelector("audio")?.readyState>=2')
 a=pg.locator("audio").first
 info=a.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<25&&v.currentTime<0.24;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
 print(info,len(ch),len(items),len(o['cues']),flush=True)
 assert info[1]>.15 and abs(o['duration']-info[0])<.1 and o['audio'] in info[2] and info[3]>0
 print(pg.evaluate("""()=>[...document.querySelectorAll('button[aria-current=step],audio,main img')].slice(0,6).map(e=>[e.outerHTML.slice(0,160),e.parentNode.className])"""),flush=True)
 links=pg.locator('.ep-timeline button')
 print('timeline',links.count(),flush=True)
 assert links.count()==len(items)
 for pos,i in enumerate(items):
  links.nth(pos).click()
  pg.wait_for_function('(i)=>document.querySelectorAll(".ep-timeline button")[i]?.getAttribute("aria-current")==="step" && !document.querySelector("audio").seeking',arg=pos)
  now=a.evaluate('v=>{v.pause();return v.currentTime}');assert abs(now-i['t'])<.36
  if pos in (0,70,139)or i['t'] in [z['t'] for z in ch]:
   pg.wait_for_function('k=>[...document.querySelectorAll("img")].some(e=>e.complete&&e.naturalWidth>0&&decodeURIComponent(e.src).includes(k))',arg=i['image'])
   if pos in (0,70,139):pg.screenshot(path=str(out/f'episode3_{pos}.jpg'),type='jpeg')
 for t in [ch[1]['t']-.34,ch[10]['t']-.29,o['duration']-1.15]:
  a.evaluate('''async (v,t)=>{v.pause();v.currentTime=t;await new Promise(r=>v.addEventListener("seeked",r,{once:true}));await v.play()}''',t)
  pg.wait_for_function('t=>document.querySelector("audio").currentTime>t+.58',arg=t)
  current=a.evaluate('v=>{v.pause();return v.currentTime}');assert links.nth(max(i for i,j in enumerate(items)if j['t']<=current)).get_attribute('aria-current')=='step'
 br.close()
 print('errors',errors[:3]);assert not errors
 (out/'ep03.json').write_text(json.dumps(dict(url=url,audio=sha(o['audio']),manifest=sha(data),info=info,marks=len(items),errors=errors)),'utf8')
