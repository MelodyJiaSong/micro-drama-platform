from base import *
from playwright.sync_api import sync_playwright
from inspectsrc import contact
def source(p):
 f=folder(p);views=linkpath(p,'views') if p.get('views') else f/'views.png'
 return [views,linkpath(p,'portrait'),f/'expressions.png']
def render():
 todo=[p for p in packs.values() if p['status']=='pending' and (folder(p)/'expressions.png').exists() and not (folder(p)/'card.jpg').exists()]
 if not todo:return
 with sync_playwright() as rt:
  br=rt.chromium.launch(channel='chrome',args=['--force-color-profile=srgb','--allow-file-access-from-files'])
  page=br.new_page(viewport={'width':2880,'height':2180})
  page.goto((w/'viewport.html').resolve().as_uri())
  for p in todo:
   pics=source(p)
   page.set_content('<!doctype html><style>body{margin:0;display:grid;background:#e8e4e1;grid-template-columns:2040px 832px;grid-template-rows:1212px 960px;gap:8px}img{width:100%;height:100%;object-fit:contain}img:last-child{grid-column:span 2}</style>'+''.join(f'<img src="{path.resolve().as_uri()}">' for path in pics))
   page.locator('img').evaluate_all("imgs=>Promise.all(imgs.map(i=>i.decode()))")
   file=folder(p)/'card.jpg';page.screenshot(path=str(file),quality=96)
   save(folder(p)/'composition.json',{q.as_posix():sha(q) for q in pics+[file]})
  br.close()
def report():
 jobs=[(p['id'],folder(p)/'card.jpg') for p in packs.values() if p['status']=='pending' and (folder(p)/'card.jpg').exists()]
 if jobs:contact(jobs,'newcards.jpg',4,285,217)
 print('new',len(jobs))
if __name__=='__main__':render();report()
