from cut8 import *
from playwright.sync_api import sync_playwright
from html import escape
def compare():
 head='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赵灵儿 · LY45 镜头对照</title><style>body{background:#f9f7f1;font:16px/1.7 system-ui;color:#183f3e;max-width:1160px;margin:auto;padding:20px 4vw 80px}header{display:flex;gap:24px;align-items:center;flex-wrap:wrap}h1{font-family:SimSun,serif;font-size:30px}a{color:#006054;text-underline-offset:4px}img{width:100%;display:block}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}label{font-size:15px}article{margin:24px 0}h3{margin-bottom:6px;font-size:17px}aside{position:sticky;top:0;background:#f9f7f1;padding:8px 0;display:grid;grid-template-columns:1fr 1fr;gap:12px;border-bottom:1px solid #d2d5bf}figure{margin:0}aside b{color:#b35834}small{color:#5b706a}@media(max-width:640px){body{padding:14px 10px}section,aside{gap:4px}h1{font-size:24px}}</style><header><h1>赵灵儿 · LY45</h1><a href="./">人物卡</a><a href="episodes.html">十集目录</a></header><img src="LY45.png" alt="LY45 正脸和两侧"><p>点击画面看大图。镜头标题可跳到整集里的对应镜头。</p><aside><span>上版 · v7</span><b>本次重绘 · v8</b></aside>'''
 out=[head]
 for n in (3,4):
  m=read(dest(n)/'audio_preview.json')
  out.append(f'<h2><a href="{escape(host+url(n))}">EP{n:02}　{m["title"].split(" · ")[1]}　▶</a></h2>')
  seen=set()
  for k,s,h,t in read(v8/f'hits{n}.json'):
   if k in seen:continue
   seen.add(k);href=host+url(n)+'&scene='+s+'&shot='+h
   title=rows[k]['title'].split(' · ')[-1]
   out.append(f'<article><h3><a href="{escape(href)}">{s.upper()} · {h}　{title}</a>　<small>{int(t)//60:02}:{int(t)%60:02}</small></h3><section>')
   for f in [get(k),frame(k)]:
    out.append(f'<a target="_blank" href="{media(f)}"><img alt="{title}" src="{media(f)}"></a>')
   out.append('</section></article>')
 txt(v8/'compare.html',''.join(out)+'</html>');promote(v8/'compare.html',stand/'compare.html')
def inspect():
 checks=[]
 with sync_playwright()as rt:
  browser=rt.chromium.launch(channel='chrome',headless=True)
  pg=browser.new_page(viewport=dict(width=1340,height=900));pg.set_default_timeout(11000)
  bad=[]
  pg.on('response',lambda r:bad.append((r.status,r.url))if r.status>=400 else None)
  for n,s,h in [(3,'s40','st3'),(3,'s43','st6'),(4,'s46','st3'),(4,'s47','st6')]:
   href=host+url(n)+'&scene='+s+'&shot='+h
   pg.goto(href,wait_until='domcontentloaded')
   m=read(dest(n)/'audio_preview.json');r=next(x for x in m['items']if x['chapter']==s and x['shot']==h)
   pg.wait_for_function('t=>Math.abs(document.querySelector("audio")?.currentTime-t)<.2',arg=r['t'])
   pg.wait_for_function('path=>{const img=document.querySelector(".sr-picture img");return img?.naturalWidth && new URL(img.src).searchParams.get("path")==path}',arg=r['frames'][0]['image'])
   img=pg.locator('.sr-picture img').first
   picurl=img.evaluate('e=>e.currentSrc');data=pg.request.get(picurl).body()
   assert hashlib.sha256(data).hexdigest()==sha(r['frames'][0]['image'])
   checks.append(dict(url=href,image=r['frames'][0]['image'],sha=hashlib.sha256(data).hexdigest()))
   img.screenshot(path=str(v8/(s+'.jpg')))
   pg.locator('.sr-views button',has_text='模型参考').first.click()
   pg.wait_for_function('path=>[...document.querySelectorAll(".sr-reference-grid img")].some(x=>x.naturalWidth>0&&new URL(x.src).searchParams.get("path")==path)',arg=rel(src))
   print('PLAYER',s,h,'ok',flush=True)
  pg.goto('http://127.0.0.1:8779/linger15/compare.html')
  pg.evaluate('Promise.all([...document.images].map(x=>x.decode()))')
  for width in (1360,390):
   pg.set_viewport_size(dict(width=width,height=920));assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not bad,bad[:4]
  save(v8/'players.json',checks);browser.close()
if __name__=='__main__':compare();inspect()
