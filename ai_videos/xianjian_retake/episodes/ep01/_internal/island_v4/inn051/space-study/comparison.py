from pathlib import Path
import json
from playwright.sync_api import sync_playwright
n=Path(__file__).resolve().parent
d=json.loads((n.parent/'coordinates.json').read_bytes())
f=d['fixed']
a=d['shots']['s3_st3']
blue='#537FB4';green='#348B6A'
def svg(content):
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" style="background:white;display:block;width:100%">'+content+'</svg>'
def rect(x,y,w,h,r,c):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def disk(x,y,r,c):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
P=lambda p:(round(480+p[0]*180), round(333-p[1]*124))
lx,ly=P(f['P2']);rx,ry=P(f['P1'])
dx,dy=P(f['D2']);ex,ey=P(f['D1'])
tx,ty=P(f['T1 · threshold'])
x,y=P(a['young']);J,K=P(a['elder'])
top=rect(0,ty-10,dx,20,0,'#CBCBCB')+rect(ex,ty-10,960-ex,20,0,'#CBCBCB')
top+=rect(dx,ty-5,ex-dx,10,0,'#C3C3C3')
for X,Y in [(dx,dy),(ex,ey)]:top+=rect(X-10,2*Y-ty,20,2*(ty-Y),2,'#A7A7A7')
for X in [lx,rx]:top+=rect(X-52,ly-52,104,104,2,'#ddd')+disk(X,ly,45,'#7B7B7B')
top+=rect(x-53,y-53,106,106,9,blue)+disk(J,K,rx-J-52,green)
front=rect(0,387,960,153,0,'#F4F4F4')
front+=rect(0,0,284,387,0,'#e7e7e7')+rect(765,0,195,387,0,'#e7e7e7')
front+='<path fill="#d6d6d6" stroke="#aaa" stroke-width="2" d="M285 387 L374 325 V-4 H285 Z M765 387 L866 325 V-4 H765 Z"/>'
for ox in [344,831]:
 front+=f'<ellipse cx="{ox}" cy="181" rx="11" ry="17" fill="none" stroke="#868686" stroke-width="5"/>'
front+=rect(286,374,478,15,0,'#b3b3b3')
def post(cx):
 return f'<path fill="#878787" d="M{cx-37} 0h74v383q-37 12 -74 0Z"/><path fill="#b9b9b9" d="M{cx-46} 382h92v34h-92Z"/><path fill="#cecece" d="M{cx+46} 382l12 -9v34l-12 9Z"/>'
front+=post(232)+post(728)
front+=rect(323,128,98,305,18,blue)
front+='<path d="M593 416L584 304Q582 256 630 247Q676 239 691 274V365L681 416Z" fill="'+green+'"/>'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':960,'height':540})
 for name,drawing in [('plan',top),('oblique',front)]:
  p.set_content('<body style="margin:0">'+svg(drawing))
  p.screenshot(path=str(n/(name+'.png')))
 p.set_viewport_size({'width':1460,'height':630})
 p.set_content('''<!DOCTYPE html><meta charset="UTF-8"><style>*{box-sizing:border-box}body{font:23px "Microsoft YaHei";margin:0;padding:36px;color:#243339;background:#f5f5f1}header,main{display:flex;justify-content:space-between;align-items:center}header{margin-bottom:26px}header b{font-size:30px}i{display:inline-block;width:20px;height:20px;background:#537FB4;margin:0 10px 0 32px;border-radius:3px}i+i{border-radius:50%;background:#348B6A}section{width:680px}p{margin:12px 0;font-size:22px}strong{font-size:25px;display:block;margin-top:17px}</style><header><b>EP1　S3 · ST3　 /　同一站位，两种表达</b><span><i></i>李逍遥<i></i>酒剑仙</span></header><main><section>'''+svg(top)+'''<strong>A　俯视图</strong><p>两人在门槛内，酒剑仙紧挨右柱，门扇向院内打开。</p></section><section>'''+svg(front)+'''<strong>B　斜前方示意图</strong><p>逍遥站着，酒剑仙坐地靠柱。门扇和门环在柱后。</p></section></main>''')
 p.screenshot(path=str(n/'compare.png'));b.close()
