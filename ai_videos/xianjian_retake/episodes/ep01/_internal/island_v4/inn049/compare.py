from check import *
import base64,mimetypes
from playwright.sync_api import sync_playwright
v0=json.loads((E/'previews/ep01_arc_v7/audio_preview.json').read_text('utf-8-sig'))
def image(p):
 p=Path(p)
 return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
def board(s):
 return next(Path(x['frames'][0]['image']) for x in v0['items'] if x['chapter']+' '+x['shot']==s)
def still(k):return Z/f'{k}.jpg'
ref=next((E/'scenes/s3/groups/g1').glob('*/upload/04_image4.jpg')).parent
def card(p,title,note):
 return f'<figure><img src="{image(p)}"><figcaption><b>{title}</b><div>{note}</div></figcaption></figure>'
out="""<!doctype html><html lang="zh"><meta charset="utf-8"><title>第一集　酒剑仙倚在哪里？</title>
<style>body{background:#141d20;color:#f6edd7;font:18px/1.45 'Microsoft YaHei';margin:auto;padding:30px 42px;max-width:1536px}h1{font:600 36px SimSun;margin:0 0 10px}h2{font-size:23px;margin:25px 0 10px;padding-top:15px;border-top:1px solid #4d5c5e}section{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.two{grid-template-columns:repeat(2,1fr)}figure{margin:0}img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:black}b{color:#f0c583}figcaption{margin:9px 0 12px}div,p{color:#c6d8d8;margin:3px 0}small{color:#adc5c5} @media(max-width:820px){section,.two{display:block}} </style>
<h1>第一集　酒剑仙倚在哪里？</h1><small>有声故事板 v7　/　正片 bf21cbc5367a　　时间各按本版，正片以实际画面切点为准。</small>
<h2>有声故事板　·　3 个镜头露出贴身的门环，合计 2 段</h2><section>"""
for s,t,n in [('s2 st21','03:10.31','看发髻上方的门环，右边另有一根柱子。'),('s2 st22','03:11.225','逍遥走近，老道还靠着门扇，圆柱在前景。'),('s3 st3','03:19.90','切回老道，背后换成了带石座的圆柱。'),('s3 st5','03:28.33','坐姿看起来偏高，支撑物在画外，单凭此帧不能定性。'),('s3 st6','03:31.625','抬脚时门环就在肩边，木门重新贴到身后。'),('s5 st5','04:48.87','再见老道时，肩后能辨出圆柱的明暗弧面。')]:
 out+=card(board(s),s.replace('s','S',1)+'　'+t,n)
out+='</section><h2>正片　·　同一段已经换过画面，仍有两处看不清靠背</h2><section>'
for k,n in [(4696,'初见两镜已补上柱脚，门环不再贴着头顶。'),(5120,'抬脚这段能看到身后柱脚，但坐姿抬高，院景也换了。'),(5216,'① 比划一小口。柱脚在画外，像平门板。'),(7048,'门环、柱身和石座都可辨，可作为空间对照。'),(7178,'② 接壶近景。头后出现一道横沿，左侧仍有竖木。'),(7754,'授剑时门扇和圆柱分开了，能看清人倚着哪根柱子。')]:
 out+=card(still(k),tag(k).replace('_',' ').replace('s','S',1)+'　'+tm(k),n)
out+='</section><h2>对照两张场景参考　·　同一扇门外，院子也应相同</h2><section class="two">'
out+=card(ref/'04_image4.jpg','BG25　客栈院落','低矮屋顶和红蓝晾衣，井在右侧。')
out+=card(ref/'05_image5.jpg','BG30　柜台与门','门外正对两层木楼，门内能看到独立的圆柱和柜台。')
out+='</section><p>核对方法　沿人物肩背往下找柱脚，再看门环是否属于另一块木板。只露木纹、近景遮挡或反打换角度时，不据此判为换了支撑物。</p></html>'
(Z/'compare.html').write_text(out,'utf-8')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1536,'height':960})
 p.goto((Z/'compare.html').as_uri())
 assert p.locator('img').evaluate_all('xs=>xs.length===14 && xs.every(x=>x.naturalWidth>0)')
 p.screenshot(path=str(Z/'compare.jpg'),quality=94,full_page=True)
 b.close()


