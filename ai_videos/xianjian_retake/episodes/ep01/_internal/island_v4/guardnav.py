from guardpublish import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766';a={**rd(W/'published.json'),**rd(ed/'link.json')};G=E/'previews/ep03_grove_playback';short=E/'previews/game_arc_03';a['duel']='/episode-preview?path='+rel(short);b=rd(Z/'preview.json')
with sync_playwright()as pw:
 brow=pw.chromium.launch(channel='chrome',headless=True);p=brow.new_page(viewport={'width':1470,'height':940},accept_downloads=True)
 p.set_default_timeout(18000);err=[];passed=[]
 p.on('pageerror',lambda ex:err.append(str(ex)[:110]))
 p.on('response',lambda r:err.append(str(r.status)+' '+r.url[:152])if r.status>=400 and 'favicon'not in r.url and 'filming.json'not in r.url else None)
 try:
  p.goto(base+a['main'],wait_until='domcontentloaded')
  p.get_by_text(title,exact=True).last.wait_for(state='visible')
  p.wait_for_timeout(640)
  print('matches', [(a[:60]) for a in p.locator('[role=treeitem]').all_text_contents() if '突围' in a or '到荷池' in a][-5:],flush=True)
  p.wait_for_timeout(1600)
  rows=p.locator('[role=treeitem]').evaluate_all("nodes=>nodes.map(n=>[n.textContent.slice(0,60),n.getAttribute('aria-expanded'),n.getAttribute('aria-selected')])")
  print([x for x in rows if '剪辑' in x[0] or '重拍' in x[0] or '仙剑' in x[0] or '影视' in x[0] or '林战'in x[0] or '突围'in x[0] or x[2]=='true'][:22],len(rows),flush=True)
  print([x for x in rows if '游戏' in x[0] or '资产库' in x[0] or '第 3 集' in x[0]][:8],flush=True)
  wr(ed/'tree.json',rows)
 finally:brow.close()
