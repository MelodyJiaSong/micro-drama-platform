from casting import *
from urllib.parse import quote
out=work/'cast_check';out.mkdir(exist_ok=True)
card=get(read(cc),'c1')
neutral,turn,look,chosen=[root/i['path']for i in card['images'][:4]]
shots=ep/'previews/summit_review_s1/_internal/frames'
film=ep/'previews/s1_summit_cut'
def media(p):return 'http://127.0.0.1:8766/api/media?path='+quote(rel(p))
def shot(s):return shots/f'st{s}.jpg'
def page(pw):
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1200,'height':520})
 return p
def capture(p,code,dest):
 p.set_content('<meta charset="utf-8"><style>body{margin:0;background:#151617;color:#f6f4ec;font-family:"Microsoft YaHei",sans-serif}img{display:block}*{box-sizing:border-box}</style>'+code)
 p.wait_for_function('()=>[...document.images].every(x=>x.naturalWidth>0)',timeout=10000)
 p.locator("main").first.screenshot(path=str(out/dest))
if __name__=='__main__':
 with sync_playwright() as pw:
  p=page(pw)
  capture(p,'<main style="display:flex;gap:6px;padding:6px">'+''.join(f'<section style="flex:1"><img src="{media(f)}" style="width:100%"><center style="line-height:40px">{s}</center></section>' for f,s in [(chosen,'原选 X48'),(look,'B 版近照'),(neutral,'S1 定妆参考')])+'</main>','three.png')
  capture(p,'<main style="display:grid;grid-template-columns: repeat(3,1fr);gap:4px">'+''.join(f'<section><img src="{media(shot(s))}" style="width:100%"><center style="line-height:24px">st{s}</center></section>'for s in [26,4,10,14,15,20])+'</main>','shots.png')
  p.context.browser.close()
