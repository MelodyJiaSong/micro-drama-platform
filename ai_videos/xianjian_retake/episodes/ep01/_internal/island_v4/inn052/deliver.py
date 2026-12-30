from pathlib import Path
import json,html,hashlib,zipfile
U=Path(__file__).parent
r=U.parents[2]/'previews/ep01_inn052'
d=json.loads((r/'audio_preview.json').read_bytes())
gs=d['seedance']['groups'];items=d['items']
def rel(path):return '_internal/'+path.split('/_internal/')[-1]
def clock(frame):return f'{frame//1440:02d}:{frame/24%60:05.2f}'
def key(i):return i['key'].replace('_',' · ').upper()
doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EP1 ／ 门口戏空间审看</title>
<style>*{box-sizing:border-box}body{margin:auto;padding:32px 4vw;max-width:1440px;font:16px/1.65 system-ui,"Microsoft YaHei";background:#fbf7ee;color:#2b312e}h1,h2,h3{line-height:1.3}h1{font-size:clamp(23px,3vw,40px);margin:10px 0}small,summary,b{font-weight:700;color:#276050}header,section{border-bottom:1px solid #c6c5b9;padding-bottom:16px}main{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(270px,1fr);gap:28px;margin:24px auto}article{align-self:start;position:sticky;top:18px}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(115px,1fr));gap:6px}button,summary{cursor:pointer}button{background:#eae4d7;color:#323b39;text-align:left;border:none;padding:10px;border-radius:6px;font:inherit;font-size:14px}button[aria-current=true]{color:white;background:#215b4b}img,audio{display:block;width:100%;border-radius:9px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:14px;background:#f2ebdd;padding:15px}a{color:#215b4b}#caption{min-height:48px}#body{padding-top:10px}summary{padding-top:12px}#code{font-size:13px;color:#774426} @media(max-width:800px){main{display:block}article{position:relative;top:auto}body{padding:16px}}</style>
<header><small>仙剑奇侠传　／　EP 01　　重拍前审看　 ·　28 镜　28 份独立参考</small><h1>门槛边的酒剑仙</h1>蓝色代表李逍遥，绿色代表酒剑仙，赭色是瓷壶。位置图仅表示人与物件的相对位置和倚靠关系，表演和光色由 Seedance 自行处理。真人造型、道具和声音另见各组原件。<br>从堂内看，右侧木柱有石座。铁环在向院内敞开的门扇上。院中保留低瓦房、晾衣架和石井。</header>
<main><article><img id="img"><div id="caption"></div><audio controls preload="metadata" id="track" src="_internal/ep01-review.wav"></audio><p id="code"></p><h2 id="title"></h2><p id="body"></p><b id="pos"></b><p>先看 S2 ST22 和 S3 ST3，确认换机位后仍然靠同一根柱子。再看 S5 ST6–9 的交壶和 S6 ST7–10 的离场。</p><small>沿用 EP1 原片混音，约 01:36。00:33.63 从讨酒跳过客房戏，接回提酒段。每镜单独准备，拟生成 131 秒，实际剪辑取其中 95.92 秒。未生成新镜头。</small></article><div id="menu"></div></main>
<script>const data=DATA,el=id=>document.getElementById(id),track=el('track'),items=data.items;let active=-1;
function show(i){if(i===active)return;active=i;let row=items[i];el('img').src='_internal/'+row.image.split('/_internal/').pop();el('title').textContent=row.title;el('pos').textContent=row.note;el('body').textContent=row.detail;el('code').textContent=row.badge+'　／　审看第 '+(i+1)+' 镜';document.querySelectorAll('button').forEach((e,j)=>e.setAttribute('aria-current',j===i))}
function update(){const t=track.currentTime;show(Math.max(0,items.findLastIndex(x=>x.t<=t)));let line=data.cues.find(c=>c.t<=t&&t<c.end);el('caption').textContent=line?line.who+'　'+line.text:''}
track.ontimeupdate=update;track.onseeked=update;el('menu').innerHTML=MENU;
document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{track.currentTime=items[i].t+.01;show(i)});update()</script></html>'''
menu=''
for g in gs:
 shots=[items[s['item']-1] for s in g['shots']]
 t=(r/rel(g['promptPath'])).read_text('utf-8')
 menu+=f'<section><h3>{g["id"]}　{g["title"]}</h3><nav>'+''.join(f'<button>{key(x)}</button>' for x in shots)+'</nav>'
 menu+='<details><summary>查看提示词与原件 · '+str(g['seconds'])+' 秒</summary><pre>'+html.escape(t)+'</pre>'+''.join(f'<a href="{rel(x["path"])}">{x["tag"]}　{x["name"]}</a><br>' for x in g['inputs'])+'</details></section>'
page=doc.replace('=DATA,','='+json.dumps(d,ensure_ascii=False)+',').replace('=MENU;','='+json.dumps(menu,ensure_ascii=False)+';')
(r/'审看.html').write_bytes(page.encode())
import runpy
runpy.run_path(str(U/'sheet.py'))
files=[r/'审看.html',r/'audio_preview.json',r/rel(d['audio']),r/'_internal/inn.blend',r/'_internal/calibration.json',r/'_internal/positions-28.png',r/'_internal/key-cuts.png',r/'README.md']
for g in gs:
 files.append(r/rel(g['promptPath']))
 files.extend(r/rel(x['path']) for x in g['inputs'])
z=r/'ep01-inn052.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as w:
 for f in files:w.write(f,f.relative_to(r))
with zipfile.ZipFile(z) as w:
 assert w.testzip()==None and len(w.namelist())==len(files)==245
print(z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest())
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page();p.goto((r/'审看.html').as_uri());assert p.locator('button').count()==28
 for n in (1,10,15,20,25,28):
  p.locator('button').nth(n-1).click()
  p.locator('img').evaluate('e=>e.decode()')
  assert p.locator('#title').inner_text()==items[n-1]['title']
 assert p.locator('audio').evaluate('a=>a.duration>95')
 b.close()
