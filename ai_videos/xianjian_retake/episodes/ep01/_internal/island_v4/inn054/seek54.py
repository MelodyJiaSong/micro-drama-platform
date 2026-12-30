from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn054')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn053_cut/preview.json')
src=Path(d['video'])
master=I/'inn046/mix.wav'

from playwright.sync_api import sync_playwright
folder=P/'ep01_inn054_cut'
q=read(folder/'preview.json')
url=f'http://127.0.0.1:8766/episode-preview?path={folder.as_posix()}&v={q["editVersion"]}'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page()
 p.goto(url,wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v=p.locator('.ep-player video').first
 p.wait_for_timeout(750)
 print(v.evaluate('v=>[v.duration,v.currentSrc,v.muted,v.volume]'))
 assert q['editVersion'] in v.evaluate('v=>v.currentSrc')

 print(p.locator('.ep-thumb').count())
 log=[]
 for i in [0,50,51,52,53,72,73,74,75,76,77,94,96,114]:
  it=q['items'][i]
  thumb=p.locator('.ep-thumb').nth(i)
  thumb.click(timeout=4500)
  p.wait_for_timeout(130)
  v.evaluate('v=>v.pause()')
  p.wait_for_timeout(140)
  t=v.evaluate('v=>v.currentTime')
  active=thumb.evaluate('x=>x.parentElement.classList.contains("ep-on")')
  print(i,it['shot'],round(t-it['t'],3),active)
  log.append([i,t,it['t'],active])
 (W/'seek.json').write_text(json.dumps(dict(hash=q['sha256'],log=log)))
 assert all(ok and abs(t-u)<.45 for i,t,u,ok in log),log
 b.close()

