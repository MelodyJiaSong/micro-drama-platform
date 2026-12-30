from integrate import *
from html import escape
from playwright.sync_api import sync_playwright
from updatecard import direct
def clock(t):
 t=round(t);return f'{t//60:02}:{t%60:02}'
def makepage():
 shelves=[];thumb=[];seen=set()
 head='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仙剑奇侠传 · 十集分镜</title>
<style>*{box-sizing:border-box}body{background:#f8f6f0;margin:auto;color:#243f40;max-width:1220px;padding:30px 4vw 72px;font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif}a{color:#21625d;text-underline-offset:5px}header,nav{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}header{padding-bottom:17px;border-bottom:1px solid #bacac3;font-size:14px}h1,h2,b{font-family:"Songti SC",SimSun,serif}h1{font-size:clamp(31px,5vw,54px);margin:26px 0 4px;letter-spacing:.06em}h2{font-size:25px;margin:36px 0 14px}small,figcaption{font-size:13px;color:#596d69}main,section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}article{background:#fff;padding:12px 12px 15px;border:1px solid #e1e4d9;border-radius:5px}article a{text-decoration:none}article img,figure img{width:100%;aspect-ratio:16/9;display:block;object-fit:cover;background:#eee}article nav{margin:10px 4px 0}article b{font-size:21px}article a:hover,figure a:hover{opacity:.86}article small{margin:5px 4px;display:block}section{gap:14px;grid-template-columns:repeat(3,minmax(0,1fr))}figure{margin:0}details{padding:10px 0;border-top:1px solid #d4dbd5}summary{cursor:pointer;padding:8px 2px}p{margin:6px 0 20px}aside{padding:14px 20px;background:#e7eee9}aside a{display:inline-block;margin:3px 14px 3px 0} @media(max-width:690px){main{grid-template-columns:1fr}section{grid-template-columns:repeat(2,minmax(0,1fr))}nav{gap:9px}article b{font-size:19px}}</style>
<header><strong>仙剑奇侠传　／　故事板 v7</strong><nav><a href="./">赵灵儿 · LY45</a><a href="#spring">仙灵岛连看</a><a href="#stills">出镜分镜</a></nav></header><h1>从余杭到苏州</h1>
<p>十集有声分镜，共 51 分 35 秒。点击画面进入整集，可按场、按镜跳转。灵儿从第三集登场。</p>
<main>'''
 pics=[0,0,456,530,598,624,686,725,744,793]
 for n in range(1,11):
  m=read(new(n)/'audio_preview.json');uses=read(w/f'uses{n}.json')
  image=get(pics[n-1]) if pics[n-1] else root/m['items'][12]['image']
  title=m['title'].split(' · ')[-1]
  frames=[]
  for sc,st,t,k in uses:
   if k in seen:continue
   seen.add(k);photo=media(get(k))
   frames.append(f'<figure><a href="{photo}" target="_blank"><img loading="lazy" alt="{sc} {st}" src="{photo}"></a><figcaption>{clock(t)}　{sc.upper()} · {st}</figcaption></figure>')
  if frames:thumb.append(f'<details><summary>EP{n:02}　{title}　·　{len(frames)} 张</summary><section>{"".join(frames)}</section></details>')
  meta=f'{len(m["items"])} 镜　·　'+(f'更新 {len(frames)} 张，出现在 {len(uses)} 处'if uses else '沿用原画面')
  assert image.is_file()
  pack=next((f'<a href="{media(new(n)/it["file"])}">分镜包 ↓</a>' for it in m["downloads"]if 'boards' in it['file']),'')
  shelves.append(f'<article><a href="{escape(host+link(n))}"><img alt="{title}" src="{media(image)}"><nav><b>EP{n:02}　{title}</b><span>▶　{clock(m["duration"])}</span></nav></a><small>{meta}　 {pack}</small></article>')
 assert len(seen)==117
 def movieurl(n,label):
  q=read(p/n/'preview.json')
  return f'<a href="{host}/episode-preview?path={rel(p/n)}">{label}　{clock(q["duration"])}</a>'
 x=head+''.join(shelves)+'</main><h2 id="spring">仙灵岛 · 其他剪法</h2><aside>'
 for name,label in [('ep03_breeze_ly45','风咒与初遇 · 连看'),('ep03_spring_ly45','只看桃花泉'),('ep03_island_ly45','原时长 · 连看'),('first_meeting_ly45','原时长 · 初遇')]:
  x+=movieurl(name,label)+('<br>'if name=='ep03_spring_ly45'else '')
 x+='</aside><h2 id="stills">赵灵儿 · 117 张出镜分镜</h2><p>每张按首次出现的时间排列。展开集名查看，点图可放大。<a href="LY45-boards.zip">下载分镜和时间表</a></p>'+''.join(thumb)+'</html>'
 txt(vdir/'episodes.html',x);promote(vdir/'episodes.html',stand/'episodes.html')
 with zipfile.ZipFile(w/'LY45-boards.zip','w')as z:
  s=io.StringIO();c=csv.writer(s);c.writerow(['集','场','镜','时间（秒）','分镜'])
  for n in range(3,11):
   for sc,st,t,k in read(w/f'uses{n}.json'):
    file=f'EP{n:02}/LY45_{k}.png'
    c.writerow([n,sc,st,t,file])
    if file not in z.namelist():z.write(get(k),file)
  z.writestr('LY45.csv',s.getvalue().encode('utf-8-sig'))
 with zipfile.ZipFile(w/'LY45-boards.zip')as z:assert z.testzip()==None and len(z.namelist())==118
 promote(w/'LY45-boards.zip',stand/'LY45-boards.zip')
def test():
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome',headless=True);pg=b.new_page()
  errors=[];pg.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 else None)
  pg.goto(direct+'episodes.html');pg.set_default_timeout(25000)
  for width in [1300,390]:
   pg.set_viewport_size(dict(width=width,height=915))
   pg.evaluate('Promise.all([...document.querySelectorAll("main img")].map(im=>im.decode()))')
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert pg.locator('main article').count()==10
   pg.screenshot(path=str(w/f'shelf{width}.jpg'))
  for row in pg.locator('details').all():
   row.locator('summary').click()
   row.evaluate('e=>Promise.all([...e.querySelectorAll("img")].map(im=>{im.loading="eager";return im.decode()}))')
   row.locator('summary').click()
  assert pg.locator('figure').count()==117 and not errors,errors[:3]
  print('117 images OK, desktop + mobile')
  b.close()
if __name__=='__main__':makepage();test()
