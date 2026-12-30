from core import *
from playwright.sync_api import sync_playwright,expect
import requests
root='http://127.0.0.1:8766'
meta=read(U/'preview.json');url=root+'/episode-preview?path='+U.as_posix()+'&v='+meta['editVersion']
errors=[]
assert read(H/'served.json')==[f['sha256']for g in meta['seedance']['groups']for f in g['inputs']]
def enabled(p):
 p.set_default_timeout(24000)
 p.on('pageerror',lambda e:errors.append(str(e)[:144]))
 p.on('response',lambda r:errors.append(str(r.status)+' '+r.url) if r.status>=400 and 'lotus_pass125' in r.url else None)
def loaded(p):
 p.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
 v=p.locator('.ep-player video').first
 assert v.evaluate('v=>[v.videoWidth,v.videoHeight,v.duration]')[:2]==[1920,540]
 return v
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
 p=b.new_page(viewport={'width':1560,'height':914});enabled(p)
 p.goto(url,wait_until='domcontentloaded');v=loaded(p)
 v.evaluate("""v=>{window.cov=[];window.player=v;v.addEventListener('timeupdate',()=>cov.push(v.currentTime));v.currentTime=0;v.muted=false;v.volume=.37;v.playbackRate=1;return v.play()}""")
 p.wait_for_function('()=>window.player.currentTime>.35 && !window.player.seeking && !window.player.paused')
 for mode in ['几何走位','Seedance 镜头与参考','电影预演']:
  before=v.evaluate('v=>v.currentTime')
  p.get_by_role('button',name=mode,exact=True).click()
  z=v.evaluate('v=>[v.currentTime,v.volume,v.playbackRate,v.paused,window.player===v,getComputedStyle(v).objectPosition]')
  print(mode,z,flush=True);assert z[0]>=before-.04 and z[0]>.1 and z[1:5]==[.37,1,False,True]
  assert ('100%'in z[5])==(mode=='几何走位')
  p.wait_for_timeout(270)
 active=p.locator('[aria-selected=true][data-path]').all_text_contents()
 p.screenshot(path=str(H/'live.jpg'),quality=86)
 print('Active',active,flush=True)
 w=b.new_page(viewport={'width':1570,'height':1040});enabled(w)
 w.goto(url+'&scene=s37&shot=st21',wait_until='domcontentloaded')
 v2=loaded(w);v2.evaluate("v=>{v.pause();v.currentTime=3353/24+.004;window.player=v}")
 w.wait_for_function('()=>!window.player.seeking')
 w.wait_for_timeout(350)
 for i,mode in enumerate(['电影预演','几何走位','Seedance 镜头与参考']):
  w.get_by_role('button',name=mode,exact=True).click()
  w.wait_for_timeout(230)
  assert v2.evaluate('v=>v.paused&&v===window.player&&Math.abs(v.currentTime-3353/24)<.01')
  size=v2.bounding_box()
  assert abs(size['width']/size['height']-16/9)<.002,size
  v2.screenshot(path=str(H/f'layer{i}.png'))
  w.screenshot(path=str(H/f'web{i}.jpg'),quality=83)
 expect(w.locator('.sd-select select')).to_have_value('M068')
 for j,g in enumerate(meta['seedance']['groups'],1):
  w.locator('.sd-select select').select_option(g['id'])
  v2.evaluate('v=>v.pause()')
  expect(w.locator(".sd-line")).to_have_text(g['shots'][0]['text'])
  w.get_by_role("button",name="定格本镜参考帧").click()
  w.wait_for_function('()=>window.player.paused&&!window.player.seeking')
  assert int(v2.evaluate("v=>v.currentTime")*24)+1==shots[j-1]['mid'],(j,v2.evaluate("v=>v.currentTime"))
  assert len(g['inputs'])==w.locator('.sd-files button').count()
  assert '\n'.join(w.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text('utf8')
  if j in [1,3,10,15,18,25,27,30,44,45,46,50,64,65,67,68,69,70,72,76,80]:
   w.locator('.sd-files button').first.click()
   assert w.locator('dialog img').evaluate('async e=>{await e.decode();return [e.naturalWidth,e.naturalHeight]}')==[960,540]
   w.locator('dialog header button').click()
 print('UI verified',j,flush=True)
 w.set_viewport_size({'width':390,'height':844})
 w.goto(url+'&view=geometry&scene=s37&shot=st27',wait_until='domcontentloaded')
 v3=loaded(w);w.wait_for_timeout(700)
 assert abs(v3.evaluate('v=>v.currentTime')-145.54166666666666)<.12
 print('mobile',v3.bounding_box(),flush=True)
 w.screenshot(path=str(H/'mobile.jpg'),quality=84)
 w.close();p.bring_to_front()
 p.wait_for_function('()=>window.player.ended',timeout=225000)
 cov=p.evaluate('window.cov')
 missing=[i+1 for i,it in enumerate(meta['items'])if not any(it['t']<=a<it['end'] for a in cov)]
 stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',stats,'missed',missing,'errors',errors,flush=True)
 nav=p.locator('[aria-selected=true][data-path]').all_text_contents()
 write(H/'browser-normal.json',dict(master=meta['sha256'],pair=meta['pairedPreview']['sha256'],url=url,stats=stats,missed=missing,nav=nav,errors=errors,groups=j))
 assert not errors and not missing and any('循光踏阵'in it for it in nav),nav
 b.close()
