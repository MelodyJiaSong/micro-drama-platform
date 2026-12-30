from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
import requests,concurrent.futures
from playwright.sync_api import sync_playwright,expect
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129';data=read(N/'preview.json')
assert data['sha256']==sha(N/'review.mp4') and sha(N/'paired.mp4')==data['pairedPreview']['sha256']
groups=data['seedance']['groups'];formats=[groups[19],*groups[19]['alternatives']]
root='http://127.0.0.1:8766'
url=root+'/episode-preview?path='+N.as_posix()+'&v='+data['editVersion']
errors=[]
def watch(p):
 p.set_default_timeout(55000)
 p.on('pageerror',lambda e:errors.append(str(e)[:120]))
 p.on('response',lambda r:errors.append((r.url[:240],r.status)) if r.status>=400 and r.status!=416 else None)
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
 vpage=b.new_page(viewport={'width':1550,'height':940});watch(vpage)
 vpage.goto(url,wait_until='domcontentloaded')
 vpage.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
 v=vpage.locator('.ep-player video').first
 v.evaluate("v=>{window.seen=[];window.main=v;v.addEventListener('timeupdate',()=>seen.push(v.currentTime));v.muted=true;v.volume=.36;v.playbackRate=1.25;v.currentTime=0;return v.play()}")
 for mode in ['几何走位','Seedance 镜头与参考','电影预演']:
  vpage.get_by_role('button',name=mode,exact=True).click()
  assert v.evaluate("v=>window.main===v&&!v.paused&&v.volume===.36&&v.playbackRate===1.25")
 print('playing',flush=True)
 p=b.new_page(viewport={'width':1510,'height':970});watch(p)
 p.goto(url+'&scene=s34&shot=st17&view=seedance',wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
 vid=p.locator('.ep-player video').first
 vid.evaluate("v=>{v.pause();window.master=v}")
 opts=p.get_by_label('同镜试拍',exact=True)
 if not opts.count():
  print(p.locator('body').inner_text()[-500:],errors,flush=True)
  p.screenshot(path=str(L/'ui-miss.jpg'))
 expect(opts).to_have_count(1)
 p.get_by_role('button',name='定格本镜参考帧',exact=True).click()
 p.wait_for_function('()=>window.master.paused&&!window.master.seeking')
 t=vid.evaluate("v=>v.currentTime");assert abs(t-39.8925)<.05,t
 def compare(g):
  expect(p.locator('.sd-line')).to_have_text(g['shots'][0]['text'])
  assert '\n'.join(p.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text('utf8'),g['id']
  assert p.locator('.sd-files button').count()==len(g['inputs'])
 for g in formats:
  opts.select_option(g['id']);compare(g)
  assert vid.evaluate('v=>window.master===v&&v.paused&&v.currentTime')==t
  p.locator('.sd-files button').first.click()
  assert p.locator('dialog img').evaluate('async e=>{await e.decode();return e.naturalWidth}')==g['inputs'][0]['width']
  p.locator('dialog header button').click()
  p.screenshot(path=str(L/(g['id']+'.jpg')),quality=82)
 opts.select_option(formats[0]['id'])
 print('trial choices verified',flush=True)
 for g in groups:
  p.locator('.sd-select select').first.select_option(g['id'])
  vid.evaluate('v=>v.pause()')
  compare(g)
 print('groups',len(groups),flush=True)
 for k in [i for i in range(62,73)]:
  p.goto(root+'/evals/dataset/TC-%04d'%k,wait_until='domcontentloaded')
  p.get_by_role('heading',level=1).first.wait_for(timeout=30000)
  p.wait_for_function("()=>document.querySelectorAll('.case-prompt, .case-evidence').length>=2")
  if k<69:assert p.locator('.case-evidence').evaluate_all('async a=>{await Promise.all(a.map(i=>i.decode()));return a.length}')==4
 print('eval pages',flush=True)
 p.close();vpage.bring_to_front()
 vpage.wait_for_function('()=>window.main.ended',timeout=235000)
 cov=vpage.evaluate('window.seen')
 missing=[i+1 for i,q in enumerate(data['items'])if not any(q['t']<=x<q['end']for x in cov)]
 nav=vpage.locator('[aria-selected=true][data-path]').all_text_contents()
 rec=dict(source=sha(N/'preview.json'),url=url,master=data['sha256'],stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]'),missing=missing,nav=nav,errors=errors,groups=len(groups),trials=[g['id']for g in formats])
 print(str(rec)[:600]);write(L/'browser.json',rec);b.close()