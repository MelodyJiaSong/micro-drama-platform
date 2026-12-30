from present import *
import pymupdf as fitz
def bearing(r):
 if not r['foot']:return '无新落脚'
 f,=r['foot'];x=f['dx'];y=f['dy']
 return '　'.join([foot(r)]+[('%s %.2f'%(tag,abs(v))) for v,tag in [(x,'向前'if x>=0 else'向后'),(y,'向左' if y>=0 else '向右')] if abs(v)>.005])
text="""<!doctype html><meta charset=utf-8><title>林战 | 逐步动作记录</title>
<style>@page{size:1200px 1550px;margin:0}*{box-sizing:border-box}
body{margin:0;font-family:'Microsoft YaHei';color:#173338;background:#f7f6ef;font-size:23px;-webkit-print-color-adjust:exact}
main{position:relative;page-break-after:always;height:1550px}
main:last-child{page-break-after:avoid}
header{display:flex;align-items:center;gap:24px;color:white;background:#183538;height:103px;padding:0 47px}
header b{font-size:36px;letter-spacing:.02em}header span{color:#b5d1ca}header small{margin-left:auto;letter-spacing:.1em}
aside{margin:0 47px;padding:15px 0 19px;font-size:19px;color:#3b5a59}
article{margin:0 47px;height:318px;padding:21px 0;display:grid;grid-template-columns:452px auto;column-gap:28px;border-top:2px solid #c1d0c9}
img{width:452px;height:254.25px;display:block;margin-top:7px;border-radius:7px}
section{padding-top:1px}
h2{margin:0;display:flex;align-items:center;font-size:28px;gap:12px;height:44px}h2 i{font-style:normal;color:#f7f6ef;background:#156e62;padding:2px 11px;font-size:22px;border-radius:3px}h2 span{margin-left:auto;font-size:18px;font-weight:500;color:#476361}
nav{font-size:17px;color:#49706b;margin:6px 0 11px;font-variant-numeric:tabular-nums}
p{margin:0 0 3px;display:flex;line-height:1.44;font-size:22px;gap:14px;text-wrap:pretty}p b{color:#237467;flex-shrink:0;font-size:20px;padding-top:2px}
em{margin-top:9px;display:block;color:#884d16;font-size:18px;font-weight:bold;font-style:normal}
footer{margin:0 47px;padding-top:19px;font-size:18px;border-top:2px solid #379178;line-height:1.65;color:#395854}footer strong{color:#165d54}
</style>"""
for j in range(15):
 text+=f"""<main><header><b>林战　逐步动作记录</b><span>白模审看　/　动作 {4*j+1:02d} – {4*j+4:02d}</span><small>{j+1:02d} / 15</small></header>
 <aside>李逍遥急着赶路求药，剑法还没学成。先看眼前哪一击必须接，再看哪边有路。对手露出破绽，他才冒险抢进。</aside>"""
 for r in R[4*j:4*j+4]:
  i=r['id'];im=(K/'main'/f"x{r['sample']+1:04d}.jpg").as_uri()
  text+=f"""<article><img src="{im}"><section><h2><i>{i:02d}　{r['kind']}</i>{r['label']}<span>{phase(i)}</span></h2>
  <nav>连看　{span(r)}　　　 逐步复盘　{stamp((i-1)*freeze+r['f0']/48)}</nav>"""
  for a,c in [('观察','signal'),('动作','move'),('理由','why')]:text+=f'<p><b>{a}</b>{r[c]}</p>'
  text+=f"<em>{bearing(r)}</em></section></article>"
 text+='''<footer><strong>看图时以进林朝向为准。</strong> 俯视图的右方是前进方向，上方是他的左侧，下方是他的右侧。镜头切换时这个约定不变。<br>
 距离按同一只脚前后两次着地点测量，单位为米。放大看某一步时，按编号跳到逐步复盘，圆点表示起点，圆环表示落点。</footer></main>'''
p=K/'log.html';p.write_text(text,'utf8')
out=K/'output'/'pdf'/'林战逐步动作记录.pdf';out.parent.mkdir(exist_ok=True,parents=True)
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 tab=b.new_page();tab.goto(p.as_uri());tab.emulate_media(media='print')
 flags=tab.evaluate("""()=>Array.from(document.querySelectorAll("article")).filter(a=>!a.querySelector("img").naturalWidth || a.querySelector("em").getBoundingClientRect().bottom>a.getBoundingClientRect().bottom-6 || a.querySelector("h2").scrollHeight>44).map(a=>a.querySelector("h2").innerText)""")
 assert not flags,flags
 tab.pdf(path=str(out),print_background=True,prefer_css_page_size=True);b.close()
doc=fitz.open(out);assert len(doc)==15,len(doc)
for j,page in enumerate(doc):
 norm=lambda t:''.join(t.split())
 t=norm(page.get_text())
 assert all(norm(r[k])in t for r in R[j*4:j*4+4] for k in ['signal','move','why','label']),j
 page.get_pixmap(matrix=fitz.Matrix(.8,.8)).save(K/('p%d.png'%(j+1)))
print(out,len(doc),out.stat().st_size)
