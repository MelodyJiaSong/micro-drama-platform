from after109 import *
from playwright.sync_api import sync_playwright
host='http://127.0.0.1:8766'
def url(folder):
 d=read(folder/('audio_preview.json' if folder==out else 'preview.json'))
 return host+'/episode-preview?path='+rel(folder)+('&audio=1'if folder==out else '')+'&v='+d['editVersion']
with sync_playwright()as h:
 b=h.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1500,'height':980});p.set_default_timeout(15000)
 links={};err=[];p.on('pageerror',lambda e:err.append(str(e)[:150]))
 for folder in [out,E/'previews/ep03_grove_final109']:
  u=url(folder);p.goto(u,wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".ep-player video,.sr-stage audio")?.readyState>=2')
  p.wait_for_timeout(550)
  links[u]=p.evaluate('''()=>Array.from(document.links).filter(a=>/grove_final109|after_grove109/.test(decodeURIComponent(a.href))).map(a=>[a.innerText,a.getAttribute('href'),a.closest('nav,aside')?.className])''')
  print(u,links[u],flush=True)
 for folder in ['ep03_guard_game109','game_arc_80','ep04_lotus_path','ep03_spring_game']:
  u=host+'/episode-preview?path='+rel(E/'previews'/folder)
  p.goto(u,wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  links[u]=p.locator('.ep-player video').first.evaluate('v=>v.duration')
  print(folder,links[u],flush=True)
 b.close()
 save(W/'links.json',dict(at=now(),links=links,errors=err))

