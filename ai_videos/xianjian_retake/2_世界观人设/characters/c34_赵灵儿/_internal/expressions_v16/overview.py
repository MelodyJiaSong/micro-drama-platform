from make import *
from playwright.sync_api import sync_playwright
def render(out):
 css="""*{box-sizing:border-box}body{margin:0;background:#f5f3ec;color:#1b3949;font-family:"Microsoft YaHei",sans-serif;padding:30px 36px}
 header{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:22px}h1{font:600 42px STSong,SimSun,serif;margin:0}small{font-size:22px;color:#486867}main{display:grid;grid-template-columns:repeat(5,1fr);gap:18px}
 figure{margin:0;background:white}img{display:block;width:100%;height:442px;object-fit:cover;object-position:center top}figcaption{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;font-size:23px}
 b{font:600 27px Consolas,monospace;color:#186963}"""
 items=''.join(f'<figure><img src="{(out/(name(i)+".png")).as_uri()}"><figcaption><b>{name(i)}</b>{brief[i-31][0]}</figcaption></figure>'for i in range(31,41))
 f=w/'overview.html'
 f.write_text(f'<!doctype html><html lang="zh"><meta charset="utf-8"><style>{css}</style><header><h1>赵灵儿 · 十种笑容</h1><small>第十二轮　/　同角度试镜</small></header><main>{items}</main></html>',encoding='utf8')
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome',headless=True)
  pg=browser.new_page(viewport=dict(width=2344,height=750))
  pg.goto(f.as_uri())
  pg.evaluate('Promise.all([...document.images].map(img=>img.decode()))')
  pg.screenshot(path=str(out/'overview.jpg'),full_page=True,quality=96)
  browser.close()

