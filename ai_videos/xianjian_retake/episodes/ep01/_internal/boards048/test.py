from playwright.sync_api import sync_playwright
from pathlib import Path
import time
import json
root=Path('ai_videos/xianjian_retake/episodes/ep01/previews')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1360,'height':850})
 p.set_default_timeout(5000)
 p.on('pageerror',lambda err:print('pageerror',str(err)[:180]))
 p.goto((root/'十集有声故事板.html').resolve().as_uri())
 for i in range(1,11):
  btn=p.locator('nav button').nth(i-1)
  btn.click()
  p.wait_for_function('document.querySelector("img").naturalWidth>0 && document.querySelector("audio").readyState>0')
  p.locator('#next').click()
  assert p.locator('#shot').input_value()=='1'
  p.locator('#back').click()
  assert p.locator('#shot').input_value()=='0'
  print('offline',i,p.locator('#where').inner_text(),p.locator('audio').evaluate('a=>a.duration'),flush=True)
 p.screenshot(path=str(Path(__file__).with_name('tested.png')))
 for i in range(1,11):
  folder=root/f"ep{i:02d}_arc_v{8 if i in (3,4) else 7}"
  d=json.loads((folder/'audio_preview.json').read_text('utf-8-sig'))
  p.goto('http://127.0.0.1:8766/episode-preview?path='+folder.as_posix()+'&audio=1')
  try:
   p.locator('audio,video').first.wait_for(state='attached', timeout=11000)
   for retry in range(60):
    media=p.locator("audio,video").evaluate_all("xs=>xs.filter(x=>x.readyState>0).map(x=>x.duration)")
    if media and p.locator("img").evaluate_all("xs=>xs.some(x=>x.naturalWidth>0)"):break
    time.sleep(.15)
   else: raise RuntimeError('media/image not ready')
   media=p.locator("audio,video").evaluate_all("xs=>xs.filter(x=>x.readyState>0).map(x=>x.duration)")
   print(i,media[:2],p.locator('h1,h2').all_inner_texts()[:2],flush=True)
   assert any(abs(x-d['duration'])<.2 for x in media)
  except Exception as exc:
   print('failed',str(exc)[:100],p.locator('body').inner_text()[-320:],flush=True)
   p.screenshot(path=str(Path(__file__).with_name('error.png')))
   break
 p.goto('http://127.0.0.1:8779/linger15/episodes.html')
 print('directory',p.title(),[a.get_attribute('href') for a in p.locator('a').all() if 'arc_v' in (a.get_attribute('href') or '')][:11])
 b.close()
