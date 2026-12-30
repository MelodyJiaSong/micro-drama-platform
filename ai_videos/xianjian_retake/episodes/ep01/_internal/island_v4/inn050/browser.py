from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json
def rd(path):return json.loads(path.read_bytes())
import hashlib,sys
R=Path('ai_videos/xianjian_retake/episodes/ep01/previews/ep01_inn050')
d=rd(R/'audio_preview.json')
host='http://127.0.0.1:8766'
url=host+'/episode-preview?path='+R.as_posix()+'&audio=1&view=seedance'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1460,'height':950})
 p.set_default_timeout(5500)
 p.on('pageerror',lambda err:print('pageerror',str(err)[:160]))
 p.goto(host+'/evals/dataset/TC-0052')
 p.wait_for_timeout(900)
 print(p.locator('body').inner_text()[:108],p.locator('h1').all_text_contents())
 p.goto(url)
 p.wait_for_selector('.sd-line')
 def verify():
  expect(p.locator(".ep-audio-frame img")).to_have_js_property("naturalWidth",960)
  p.locator(".ep-audio-stage audio").evaluate("a=>a.readyState||new Promise(res=>a.onloadedmetadata=()=>res(true))")
 verify()
 a=p.locator('.ep-audio-stage audio')
 print(a.evaluate('a=>a.duration'))
 a.evaluate('a=>{a.playbackRate=1.5;a.volume=.15;return a.play()}')
 p.locator('.sd-switch button').first.click()
 p.wait_for_timeout(480)
 p.locator('.sd-switch button').last.click()
 assert a.evaluate('a=>a.currentTime>0.2 && !a.paused && a.playbackRate===1.5 && a.volume===.15')
 a.evaluate('a=>a.pause()')
 counter=0
 for g in d['seedance']['groups']:
  p.locator('.sd-select select').select_option(g['id'])
  expect(p.locator(".sd-line")).to_have_text(g['shots'][0]['text'])
  assert p.locator('.sd-files button').count()==len(g['inputs'])
  p.locator('.sd-prompt summary').click()
  text='\n'.join(p.locator('.sd-text p').all_text_contents())
  assert text==Path(g['promptPath']).read_text('utf-8')
  p.locator('.sd-prompt summary').click()
  for j,x in enumerate(g['shots']):
   if j:p.locator('.sd-cursor button').last.click()
   expect(p.locator(".sd-line")).to_have_text(x['text'])
   verify()
   img=p.locator('.ep-audio-frame img')
   assert d['items'][x['item']-1]['image'].split('_internal/')[1] in __import__('urllib.parse').parse.unquote(img.get_attribute('src'))
  for ref in g['inputs']:
   r=p.request.get(host+'/api/media',params={'path':ref['path']})
   assert r.ok and hashlib.sha256(r.body()).hexdigest()==ref['sha256'],ref['path']
   counter+=1
  print(g['id'],counter)
 a.evaluate('a=>a.pause()')
 assert a.evaluate('a=>a.paused')
 p.locator('.sd-switch button').first.click()
 p.locator('.sd-switch button').last.click()
 assert a.evaluate('a=>a.paused && a.currentTime>93')
 p.goto(url+'&scene=s6&shot=st7');p.wait_for_selector('.sd-line')
 verify();print(p.locator('.sd-line').inner_text()[:80])
 p.goto(host+'/evals/dataset/TC-0052')
 p.wait_for_selector('img[alt*=基准画面]')
 print(p.locator('h1').all_text_contents(),p.locator('img').evaluate_all('a=>a.map(i=>i.naturalWidth)'))
 b.close()
