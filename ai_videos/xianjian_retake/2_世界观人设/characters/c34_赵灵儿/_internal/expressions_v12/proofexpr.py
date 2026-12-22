from publish import *
from playwright.sync_api import sync_playwright
pub.mkdir(exist_ok=True,parents=True)
fs=[work/('ZL75_'+k+'.png') for k in ['E01','E03','E04','E05','E06']]
s='<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#f5f6f2;color:#203e59;font:18px Microsoft YaHei,sans-serif;padding:23px 20px}main{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}img{display:block;width:100%;border-radius:5px;margin-bottom:8px}h1{font:600 30px SimSun;margin:0 0 18px}</style><h1>赵灵儿 · ZL75　/　从静听到开怀</h1><main>'+''.join(f'<div><img src="{f.as_uri()}">{f.stem[-3:]}　{options[f.stem[-3:]][0]}</div>'for f in fs)+'</main>'
q=work/'proof_expr.html';q.write_text(s,encoding='utf8')
with sync_playwright() as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1740,height=590),device_scale_factor=1.6)
 pg.goto(q.as_uri());pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.locator('body').screenshot(path=str(pub/'first_expr.jpg'),quality=97);b.close()
import requests
assert hashlib.sha256(requests.get('http://127.0.0.1:8779/linger8/first_expr.jpg').content).hexdigest()==sha(pub/'first_expr.jpg')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',pub/'first_expr.jpg','-vf','scale=1000:-2',work/'proof_expr.jpg'],check=True)
