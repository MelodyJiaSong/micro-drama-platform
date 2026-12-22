from publish48 import *
from playwright.sync_api import sync_playwright
from urllib.parse import quote
from urllib.request import urlopen,Request
url='http://127.0.0.1:8766'
baseurl=url+'/drama?drama='+rel(show)+'&deck='
photoLink=url+'/episode-preview?path='+rel(gallery.parent)+'&audio=1'
def media(p):return url+'/api/media?path='+quote(rel(p),safe='/')
def test(which='full'):
 links=dict(cast=baseurl+'cast&id=c1',review=photoLink,board=baseurl+'board&scene=s1&shot=st14',day=baseurl+'board&scene=s7&shot=st1',video=media(video),still=media(src))
 notes={}
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome',headless=True)
  pg=br.new_page(viewport={'width':1430,'height':912})
  pg.set_default_timeout(18000)
  for k in ['cast','review','board','day']:
   if k=='review'and which=='old':continue
   errors=[]
   pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
   try:
    pg.goto(links[k],wait_until='domcontentloaded',timeout=40000)
    pg.wait_for_selector(dict(cast='.pc-actor video',review='audio, video',board='.dr-shot[aria-current="step"]',day='.dr-shot[aria-current="step"]')[k],state='attached',timeout=22000)
    if k=='cast':
     pg.wait_for_function('()=>document.querySelector(".pc-actor video").readyState>=1')
     if which!='old':
      pg.evaluate('()=>{let v=document.querySelector(".pc-actor video");v.muted=true;v.currentTime=1;}')
      pg.wait_for_function('()=>document.querySelector(".pc-actor video").readyState>=2')
    if k=='review':
     pg.wait_for_function('()=>[...document.querySelectorAll("audio")].some(t=>t.readyState>=1)')
    pg.wait_for_timeout(850)
   except Exception as e:errors.append(str(e)[:110])
   text=pg.locator('body').inner_text()
   result=pg.evaluate('''()=>({main:document.querySelector("main")?.innerText.slice(0,190),title:document.querySelector("h1")?.innerText,cue:document.querySelector(".dr-shot[aria-current=step]")?.ariaLabel,media:[...document.querySelectorAll("video,audio")].slice(0,3).map(v=>[decodeURIComponent(v.src).split('/').at(-1),v.duration||null,v.readyState]),current:[...document.querySelectorAll("img")].filter(i=>decodeURIComponent(i.src).includes("recast_X48")).filter(i=>i.naturalWidth>0).length,broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.getBoundingClientRect().top<900).length})''')
   notes[k]=dict(**result,errors=errors,mentions='X48' in text)
   print(k,str(notes[k])[:440],flush=True)
   pg.screenshot(path=str(work/('web_'+which+'_'+k+'.jpg')),type='jpeg',quality=81)
  br.close()
 if which!='old':
  for p in [src,portrait,video,li/'views'/f'{li.name}_views.png',ward/'images/v4_look.png']:
   response=urlopen(Request(media(p),headers={'Range':'bytes=0-16383'}),timeout=15)
   assert response.status in (200,206) and response.read(16384)==p.read_bytes()[:16384]
 save(work/('web_'+which+'.json'),dict(links=links,pages=notes))
if __name__=='__main__':test(sys.argv[1]if len(sys.argv)>1 else 'full')

