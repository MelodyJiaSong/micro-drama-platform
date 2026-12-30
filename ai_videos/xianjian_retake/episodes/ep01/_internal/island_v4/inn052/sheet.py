from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
n=Path(__file__).resolve().parent
r=n.parents[2]/'previews/ep01_inn052'
d=json.loads((r/'audio_preview.json').read_bytes())
tiles=[]
for j,item in enumerate(d['items'],1):
    f=Path(item['image'])
    assert f.read_bytes()==(n/'views'/(item['key']+'.png')).read_bytes()
    tiles.append(f'<section><div><b>B{j:02}</b>　'+item['title']+'</div><img src="'+f.absolute().as_uri()+'"></section>')
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport={'width':2080,'height':1200})
    p.goto((r/'审看.html').as_uri())
    p.set_content("""<!doctype html><meta charset=utf-8><style>body{background:#f0efeb;margin:36px;font:22px 'Microsoft YaHei';color:#20221e}header{display:flex;align-items:center;justify-content:space-between;margin-bottom:26px}strong{font-size:36px}main{display:grid;grid-template-columns:repeat(4,1fr);gap:18px 16px}section{background:white} b{color:#397a6d}img{display:block;width:100%}div{padding:13px 14px;font-weight:600;border-bottom:1px solid #ccc}</style><header><strong>EP01　酒剑仙门口戏　／　28 张机位图</strong><span>蓝 · 李逍遥　　 绿 · 酒剑仙　　 赭 · 瓷壶</span></header><main>"""+''.join(tiles)+'</main>')
    assert p.locator('img').evaluate_all('imgs=>imgs.every(i=>i.naturalWidth===960)') and p.locator('img').count()==28
    p.screenshot(path=str(r/'_internal/positions-28.png'),full_page=True)
    p.set_viewport_size({'width':1580,'height':600})
    p.set_content('''<!doctype html><meta charset="UTF-8"><style>body{font:22px "Microsoft YaHei";color:#203438;background:#f1f2ef;margin:32px}header{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px}header b{font-size:31px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}section{background:white}section b{color:#397a6d}img{width:100%;display:block}section div{padding:12px}h2{font-weight:500;margin:19px 0 10px;font-size:23px}</style><header><b>EP1　门槛边的酒剑仙</b><span>蓝 · 李逍遥　　 绿 · 酒剑仙　　 赭 · 瓷壶</span></header>'''+''.join('<h2>'+title+'</h2><main>'+''.join(tiles[j-1] for j in nums)+'</main>' for title,nums in [('01　换机位，酒剑仙始终坐地靠右柱',[2,5,7]),('02　壶从逍遥手里递出，喝完再交回',[15,16,17]),('03　起身、跨槛，最后从院外反打大堂',[25,26,28])]))
    assert p.locator('img').evaluate_all('imgs=>imgs.length==9 && imgs.every(i=>i.naturalWidth===960)')
    p.screenshot(path=str(r/'_internal/key-cuts.png'),full_page=True)
    b.close()
