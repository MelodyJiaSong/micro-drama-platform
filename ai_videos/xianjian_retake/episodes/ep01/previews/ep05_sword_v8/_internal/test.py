from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
from playwright.sync_api import sync_playwright
b=read(out/'preview.json')
pw=sync_playwright().start()
br=pw.chromium.launch(channel='chrome',headless=True)
pg=br.new_page(viewport={'width':1500,'height':960});pg.set_default_timeout(6000)
pg.goto('http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep05_sword_v8&v='+b['sha256'][:12]);pg.wait_for_timeout(1400)
v=pg.locator('video').first
import urllib.request,urllib.parse
assert v.evaluate('v=>v.duration')==191.7
switch=lambda s:pg.get_by_text(s,exact=True).click()
v.evaluate('v=>{v.volume=.31;v.playbackRate=1.5;return v.play()}')
pg.wait_for_timeout(250);switch('Seedance 镜头与参考')
assert v.evaluate('v=>!v.paused&&v.currentTime>0&&v.volume==.31&&v.playbackRate==1.5')
v.evaluate('v=>v.pause()')
t=v.evaluate('v=>v.currentTime');switch('完整预览');assert v.evaluate('v=>v.paused&&v.currentTime')==t
switch('Seedance 镜头与参考')
v.evaluate('v=>v.playbackRate=.5')
for j,(i,g) in enumerate(zip(b['items'],b['seedance']['groups'])):
 seg=pg.locator('.ep-seg').nth(j)
 if j%2:pg.locator('main select').select_option(index=j)
 else:seg.click()
 v.evaluate('v=>v.pause()');pg.wait_for_timeout(120)
 assert seg.get_attribute('aria-current')=='step',(j,v.evaluate('v=>v.currentTime'))
 assert abs(v.evaluate('v=>v.currentTime')-i['t'])<.12,(j,i['t'],v.evaluate('v=>v.currentTime'))
 assert g['shots'][0]['text'] in pg.locator('main').inner_text(),j
 assert '\n'.join(pg.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text(encoding='utf8')
 for f,h in [(r['path'],r['sha256']) for r in g['inputs']]:
  url='http://127.0.0.1:8766/api/media?path='+urllib.parse.quote(f,safe='')
  with urllib.request.urlopen(url) as resp:assert hashlib.sha256(resp.read()).hexdigest()==h
print('36 checked',flush=True)
switch('完整预览')
v.evaluate('v=>{v.currentTime=0;v.playbackRate=4;return v.play()}')
observed=set()
while not v.evaluate('v=>v.ended'):
 observed.add(pg.locator('.ep-seg.ep-on').first.get_attribute('aria-label'));pg.wait_for_timeout(140)
print(len(observed),v.evaluate('v=>v.currentTime'));br.close()

