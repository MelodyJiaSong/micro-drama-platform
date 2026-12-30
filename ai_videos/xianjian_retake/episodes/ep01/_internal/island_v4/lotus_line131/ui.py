from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take131'
B=E/'previews/ep03_lotus_lab131'
d=read(O/'preview.json');old=Path(d['video'])
assert sha(old)==d['sha256']==read(W/'cutB/cut.json')['sha']
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
from playwright.sync_api import sync_playwright
links=read(U/'urls.json')
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1440,'height':910})
 p.set_default_timeout(45000)
 p.on('pageerror',lambda e:print(str(e)[:175],flush=True))
 p.on('response',lambda r:print(r.status,r.url[-100:],flush=True) if r.status>=400 and r.status!=416 and 'filming.json' not in r.url else None)
 for key,f,scene,st in [('pending',B,'s34','st15'),('film',T,'s34','st14')]:
  docu=read(f/'preview.json')
  assert p.goto(links[key]+f'&scene={scene}&shot={st}&view=seedance',wait_until='domcontentloaded').ok
  p.wait_for_timeout(3500)
  print(key,p.locator('body').inner_text()[-40:],flush=True)
  sel=p.locator('.sd-select select').first
  if not sel.count() and p.get_by_role('button',name='Seedance 镜头与参考',exact=True).count():p.get_by_role('button',name='Seedance 镜头与参考',exact=True).click()
  try:sel.wait_for(state='attached',timeout=10500)
  except Exception:
   print(p.locator('body').inner_text()[-350:],flush=True);continue
  print(key,sel.input_value(),p.locator('.ep-seg').count(),flush=True)
  vs=p.locator('.ep-player video').first
  vs.evaluate('v=>v.pause()')
  groups=docu['seedance']['groups']
  for g in (groups):
   sel.select_option(g['id'])
   p.wait_for_timeout(75)
   shown='\n'.join(p.locator('.sd-text p').all_text_contents())
   if shown!=Path(g['promptPath']).read_text('utf8'):
    p.wait_for_timeout(450);shown='\n'.join(p.locator('.sd-text p').all_text_contents())
   assert shown==Path(g['promptPath']).read_text('utf8'),(g['id'],shown[:80])
   if key=='pending' and g['id'] in ['M017','M018']:assert not any(w in shown for w in ['我没动','哎哟','音频1']) and '无对白' in shown
   if g['id']=='M002':assert '双手空着' in shown and '收刀'not in shown; print(shown[-80:],flush=True)
   assert len(g['inputs'])==p.locator('.sd-files button').count()
   assert all(sha(x['path'])==x['sha256'] for x in g['inputs'])
  print('ok',key,flush=True)
 b.close()