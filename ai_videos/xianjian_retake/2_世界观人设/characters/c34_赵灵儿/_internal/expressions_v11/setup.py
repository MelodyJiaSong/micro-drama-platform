from pathlib import Path
w=Path(__file__).resolve().parent
o=w.parent/'expressions_v10'
def read(n):return (o/n).read_text(encoding='utf8')
def put(n,s):(w/n).write_text(s,encoding='utf8')
def apply(s,reps):
 for a,b in reps:
  assert a in s,a
  s=s.replace(a,b)
 return s
p=apply(read('publish.py'),[('linger6','linger7'),('第六轮','第七轮'),('61,71','71,81'),('expressions_v10','expressions_v11'),('[sha(portrait),sha(base)]','[sha(portrait)]'),('im.height>im.width','abs(im.height-im.width)<=5'),("f.stem+'_'+t+'.png'","f.stem+'_'+options[int(f.stem[-2:])-71][1]+'_'+t+'.png'")])
put('publish.py',p)
g=apply(read('gallery.html'),[('眉眼含春','鼻形与唇形'),('试妆　 06','试妆　 07'),('以 ZL60 为底图，看看她从浅浅的笑意到开怀大笑的样子。','ZL60 正面试妆 · 同一列采用相同的鼻形设计，搭配两种唇形。'),('十张总览 ↗','全脸总览 ↗</a><a href="details.jpg" target="_blank">鼻唇特写 ↗'),('i+61','i+71'),('61+j','71+j'),('i-61','i-71'),('4/5','1/1'),('4/5','1/1')] if False else [('眉眼含春','鼻形与唇形'),('试妆　 06','试妆　 07'),('以 ZL60 为底图，看看她从浅浅的笑意到开怀大笑的样子。','ZL60 正面试妆 · 五种鼻形设计，各搭配两种唇形。'),('十张总览 ↗','全脸总览 ↗</a><a href="details.jpg" target="_blank">鼻唇特写 ↗'),('i+61','i+71'),('61+j','71+j'),('i-61','i-71'),('4/5','1/1'),("['全部十张','浅笑','欢喜']","['全部十张','第一排','第二排']"),('<nav id="filter"></nav>', '<nav id="filter"></nav><nav><button id="full">全脸</button><button id="zoom">放大鼻唇</button></nav>'),('<button id="prev">','<button id="toggle">放大鼻唇</button><button id="prev">'),('target="_blank"><img alt="','target="_blank"><span class="tile"><img alt="'),('src="\'+path+\'">\'+label(i)','src="\'+path+\'"></span>\'+label(i)'),('<button class="vs">对原版','<button class="twins">同组</button><button class="vs">原版'),("el.querySelector('.vs').onclick=", "el.querySelector('.twins').onclick=()=>show([71+j%5,76+j%5]);el.querySelector('.vs').onclick="),('点照片看大图，点「对原版」和 ZL60 的正脸比较。','点「同组」并排看同一鼻形的两款设计，点「原版」对照 ZL60。名称代表设计方向，成图以照片为准。'),("filter(0);refresh();","""function zoom(on){
 document.body.classList.toggle('zoomed',on);
 $('#full').setAttribute('aria-pressed',!on);$('#zoom').setAttribute('aria-pressed',on);$('#toggle').textContent=on?'看全脸':'放大鼻唇';
}
$('#full').onclick=()=>zoom(false);$('#zoom').onclick=()=>zoom(true);$('#toggle').onclick=()=>zoom(!document.body.classList.contains('zoomed'));
filter(0);refresh();zoom(new URLSearchParams(location.search).get('view')==='detail');""")])
g=g.replace('</style>',"""
.cover,.tile{position:relative;overflow:hidden;display:block}
#viewer .tile{width:min(82vw,72dvh);aspect-ratio:1}
#viewer.pair .tile{width:min(43vw,70dvh)}
#viewer .tile img,#viewer .base .tile img{width:100%;height:100%;max-width:none;max-height:none;object-fit:cover}
body.zoomed .cover,body.zoomed .tile{aspect-ratio:1.26}
body.zoomed .cover img,body.zoomed #viewer .tile img,body.zoomed #viewer .base .tile img{position:absolute;width:380%!important;height:auto!important;max-width:none;max-height:none;top:50%;left:50%;transform:translate(calc(-1 * var(--cx, 54.7%)),calc(-1 * var(--cy, 46.5%)))}
figure aside button{font-size:12px;padding:3px 6px}
#grid figure{display:flex;flex-direction:column}#grid figure[hidden]{display:none}
figcaption{align-items:flex-start}#viewer section{min-width:0}#viewer .tile{margin:auto}
@media(max-width:760px){#viewer.pair .tile{width:min(79vw,30dvh)}dialog nav button{padding:3px 6px}#viewer.pair{align-items:center}figure aside button{font-size:11px;padding:3px 5px}#grid figure{order:var(--order)}.toolbar{position:static}}
/* centers */
</style>""")
g=g.replace("const im='ZL'+i+'.png';","el.style.setProperty('--order',j%5*2+Math.floor(j/5));const im='ZL'+i+'.png';")
g=g.replace("sec.className=i===60?", "sec.dataset.num=i;sec.className=i===60?").replace("el.style.setProperty('--order'", "el.dataset.num=i;el.style.setProperty('--order'")
if (w/'centers.json').exists():
 import json
 centers=json.loads((w/'centers.json').read_text())
 g=g.replace('/* centers */',''.join('[data-num="'+i+'"]{--cx:'+str(x)+'%;--cy:'+str(y)+'%}' for i,(x,y) in centers.items()))
put('gallery.html',g)
b=apply(read('browser.py'),[('linger6','linger7'),('61,71','71,81'),('i==61','i==71'),('ZL70','ZL80'),('ZL62','ZL72'),('ZL68','ZL78'),('pair=60,65','pair=60,75'),("'lineup.jpg','index.html'","'lineup.jpg','details.jpg','index.html'"),("  pg.locator('.vs').first.click()", """  pg.locator('#zoom').click()
  check()
  for j in range(5):
   pg.locator('.twins').nth(j).click()
   assert pg.locator('#viewer img').evaluate_all("els=>els.map(i=>i.getAttribute('src'))")==[f'ZL{71+j}.png',f'ZL{76+j}.png']
   assert pg.locator('dialog').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
   pg.locator('#toggle').click()
   pg.locator('#toggle').click()
   pg.locator('#close').click()
  pg.locator('.vs').first.click()"""),(" pg.goto(url+'?pair=60,75')",""" pg.evaluate("()=>zoom(true)")
 pg.locator('main').screenshot(path=str(pub/'details.jpg'),quality=97)
 pg.goto(url+'?pair=60,75')""")])
put('browser.py',b)

