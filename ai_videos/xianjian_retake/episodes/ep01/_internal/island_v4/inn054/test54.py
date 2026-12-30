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
 v.evaluate('async v=>{v.currentTime=0;v.playbackRate=3.5;await v.play()}')
 p.wait_for_timeout(1500)
 print(v.evaluate('v=>[v.currentTime,v.playbackRate,v.paused]'))
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=370000)
 info=v.evaluate('v=>[v.currentTime,v.error?.message,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',info)
 (W/'play.json').write_text(json.dumps(dict(hash=q['sha256'],end=info)))
 b.close()

