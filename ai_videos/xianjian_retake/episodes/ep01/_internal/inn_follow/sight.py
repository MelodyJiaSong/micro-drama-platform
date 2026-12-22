from playwright.sync_api import sync_playwright
from pathlib import Path
import json
q=Path(__file__).resolve().parent;dest=q.parents[1]/'previews/s2_welcome_cut/_internal'
html="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}body{width:1370px;padding:28px 25px;font-family:"Microsoft YaHei";background:#141d1c;color:#f8f4e8}header{font-size:25px;letter-spacing:1px}header small{font-size:16px;float:right;margin-top:7px;color:#a8b4af}section{display:flex;gap:12px;margin:16px 0 9px}figure{width:432px}img{width:100%}p{font-size:17px;line-height:1.65;padding:4px 0 2px 0}b{color:#e0bf85;font-family:Consolas;font-size:18px;margin-right:12px}h2{font-size:19px;font-weight:normal;line-height:1.54;color:#d9ebe2;background:#263934;padding:10px 14px}</style><header>第二场　／　说给谁听<small>剪辑版原帧　·　时间从第二场开始计算</small></header>"""
seq=[
([(8.66,'“怎么才来啊”'),(14.05,'“逍遥”'),(15.19,'“替我招呼着”')],'李大娘先抬眼看他，逍遥没回看。迎客之后，她喊名字时仍朝着客人。等她转身，脸已经被挡住了。'),
([(18.54,'“这间客栈”'),(26.55,'听见“客官”'),(32.33,'“谁也不许上楼”')],'这几处首领在画右，视线朝画左的逍遥。近景裁得紧，但方向基本能接上。'),
([(36.08,'右手刚伸进衣襟'),(36.25,'切到下一组素材'),(37.72,'“拿着”')],'切点前首领侧对逍遥，切点后突然正对镜头。再看他递钱时，手往画左伸，脸仍向前。')]
for row,desc in seq:
 html+='<section>'+''.join(f'<figure><img src="{(q/"eyes"/("%.2f.png"%t)).as_uri()}"><p><b>00:{t:05.2f}</b>{txt}</p></figure>' for t,txt in row)+'</section><h2>'+desc+'</h2>'
f=q/'eyelines.html';f.write_text(html,'utf8')
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1370,'height':660});p.goto(f.as_uri());p.evaluate("async()=>Promise.all([...document.images].map(x=>x.decode()))");p.screenshot(path=str(dest/'eyelines.jpg'),full_page=True,type='jpeg',quality=94);b.close()
