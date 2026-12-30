from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
n=Path(__file__).resolve().parent
r=n.parents[2]/'previews/ep01_inn050'
d=json.loads((r/'audio_preview.json').read_bytes())
tiles=[]
for item in d['items']:
    f=Path(item['image'])
    assert f.read_bytes()==(n/'maps'/(item['key']+'.png')).read_bytes()
    tiles.append('<section><div>'+item['title']+'</div><img src="'+f.absolute().as_uri()+'"></section>')
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport={'width':2080,'height':1200})
    p.goto((r/'审看.html').as_uri())
    p.set_content("""<!doctype html><meta charset=utf-8><style>body{background:#f0efeb;margin:36px;font:22px 'Microsoft YaHei';color:#20221e}header{display:flex;align-items:center;justify-content:space-between;margin-bottom:26px}strong{font-size:36px}main{display:grid;grid-template-columns:repeat(4,1fr);gap:18px 16px}section{background:white}img{display:block;width:100%}div{padding:13px 14px;font-weight:600;border-bottom:1px solid #ccc}</style><header><strong>EP01　酒剑仙门口戏　／　28 张位置图</strong><span>上方为院子，下方为大堂　 ·　仅看人物和物件的相对位置</span></header><main>"""+''.join(tiles)+'</main>')
    assert p.locator('img').evaluate_all('imgs=>imgs.every(i=>i.naturalWidth===960)') and p.locator('img').count()==28
    p.screenshot(path=str(r/'_internal/positions-28.png'),full_page=True)
    b.close()
