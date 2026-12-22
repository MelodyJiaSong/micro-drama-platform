from pathlib import Path
import json,zipfile,urllib.request
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8851/'
D=json.loads(Path('timing.json').read_text('utf8'))
assert all(a['end']==b['start'] for a,b in zip(D,D[1:]))
with zipfile.ZipFile('Judge.zip') as z:
 for f in z.namelist():
  assert z.read(f)==Path(f).read_bytes()
  if f.endswith(('.html','.json')):assert urllib.request.urlopen(base+f).read()==z.read(f)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 t=b.new_page(viewport={'width':390,'height':840})
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 for prefix in (base,Path.cwd().as_uri()+'/'):
  t.goto(prefix+'map.html')
  print(t.evaluate('[document.body.scrollWidth,document.querySelectorAll("section").length,document.querySelectorAll("details").length]'))
  t.locator('#n').fill('1')
  assert 'Meets' in t.inner_text('#test')
  links=t.locator('a[href*="?shot="]').evaluate_all('xs=>xs.map(x=>x.href)')
  assert len(links)==45
  for i,url in enumerate(links):
   t.goto(url)
   idx=i+25 if i<10 else i-10
   assert t.evaluate('last')==idx
   assert abs(t.evaluate('audio.currentTime')-D[idx]['start'])<.15
   if i<10:
    t.click('#inspect')
    assert json.loads(t.inner_text('#source'))==json.loads(Path('lab.json').read_text('utf8'))['steps'][i]['input']
    assert t.evaluate("document.querySelector('#io').scrollWidth<=document.querySelector('#io').clientWidth+1")
    t.click('#closeIO')
   if i==2:t.locator('#film').screenshot(path='sample27mobile.png')
  t.goto(prefix+'atlas.html')
  t.click('#start')
  t.wait_for_function('audio.currentTime>0.2')
  t.click('#play')
  assert t.evaluate('audio.paused')
  t.evaluate('jump(D-1)')
  t.click('#play')
  t.wait_for_function('audio.ended')
  print('end',t.evaluate('[last,audio.duration]'))
 assert not errors,errors
 b.close()
