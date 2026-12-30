from ovalwideart import *
from playwright.sync_api import sync_playwright
def proof():
 fs=[p for p in sorted(J.glob('*.png'))]
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome',headless=True)
  p=b.new_page(viewport=dict(width=1612,height=100))
  html='<meta charset=utf-8><style>body{background:#124;color:white;margin:0;display:grid;grid-template-columns:800px 800px;gap:7px}img{width:800px}</style>'+''.join(f'<div>{x.name} {Image.open(x).size}<br><img src="{x.as_uri()}"></div>'for x in fs)
  f=V/'view.html';f.write_text(html,encoding='utf8');p.goto(f.as_uri());p.screenshot(path=str(V/'probe.jpg'),full_page=True,quality=92);b.close()
if __name__=='__main__':proof()
