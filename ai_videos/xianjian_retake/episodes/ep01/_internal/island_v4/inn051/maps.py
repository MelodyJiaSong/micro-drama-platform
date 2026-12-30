"""生成供提交的黑白站位图。只依赖平面坐标，不读取任何渲染素材。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, hashlib
from PIL import Image
N=Path(__file__).parent
xy=json.loads((N/'coordinates.json').read_bytes())
assert xy['layout']==hashlib.sha256((N.parent/'inn050/inn.blend').read_bytes()).hexdigest()
out=N/'maps';out.mkdir(exist_ok=True)
def screen(pos):
    x,y=pos
    return (round(480+x*180),round(310-105*y))
def label(x,y,t,sz=24,bold=0):
    return f'<text x="{x}" y="{y+sz*.35}" font-size="{sz}" font-weight="{700 if bold else 400}" text-anchor="middle">{t}</text>'
def dot(x,y,r,t,person=False):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" stroke-width="{5 if person else 3}" stroke="black" fill="white"/>'+
        ('' if person else f'<circle cx="{x}" cy="{y}" r="{r-7}" stroke-width="1.8" stroke="black" fill="white"/>')+
        label(x,y,t,24 if person else 22,person))
def box(x,y,w,h,stroke=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="black" stroke-width="{stroke}"/>'
def plan(j,key,marks):
    fixed=xy['fixed']
    ax,ay=screen(fixed['P2']);bx,by=screen(fixed['P1'])
    tx,ty=screen(fixed['T1 · threshold'])
    lx,ly=screen(fixed['D2']);rx,ry=screen(fixed['D1'])
    doc=['<svg viewBox="0 0 960 540" xmlns="http://www.w3.org/2000/svg" style="display:block;background:white;font-family:Microsoft YaHei,sans-serif">']
    doc+=[label(78,33,key.upper().replace('_',' · '),19,1),label(480,49,'院  子',25,1),
          label(480,500,'大  堂',25,1),label(199,79,'柳树',21),label(613,49,'晾衣架',21),dot(871,77,38,'井'),
          box(lx-6,117,12,ty-117,3),box(rx-6,117,12,ty-117,3),
          label(lx-47,177,'门扇',22),label(rx+47,177,'门扇',22),
          box(18,ty-4,lx-24,8),box(rx+6,ty-4,936-rx,8),
          box(lx,ty-3,rx-lx,6),label(tx,ty-27,'门槛',21),
          dot(ax,ay,43,'左柱'),dot(bx,by,43,'右柱'),box(32,373,96,91),label(80,418,'柜台',22)]
    if marks['young']:
        x,y=screen(marks['young'])
        if j==12:y=449
        if j==25:x+=21
        if j in (27,28):y=309
        doc.append(dot(x,y,50,'李逍遥',True))
    if marks['elder']:
        ex,ey=screen(marks['elder'])
        if j<25:ex=bx-93
        if j==25:ex-=30
        if j==26:ey=180
        doc.append(dot(ex,ey,50,'酒剑仙',True))
    if marks['pot']:
        hx,hy=screen(marks['pot'])
        if j in (12,13,14,18,19,20):hx,hy=x+86,y
        if j==16:hx,hy=ex-86,ey
        if j in (15,17):hx,hy=(x+ex)//2,(y+ey)//2
        doc.extend([box(hx-24,hy-23,48,46,3),label(hx,hy,'壶',23,1)])
    return ''.join(doc)+'</svg>'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-lcd-text','--force-color-profile=srgb'])
    p=b.new_page(viewport={'width':960,'height':540})
    for i,(key,marks) in enumerate(xy['shots'].items(),1):
        source=plan(i,key,marks)
        p.set_content('<!doctype html><meta charset=utf-8><body style="margin:0">'+source)
        p.evaluate('document.fonts.ready')
        assert p.locator('svg').bounding_box()['height']==540
        file=out/(key+'.png')
        p.screenshot(path=str(file))
        with Image.open(file) as im:
            assert im.size==(960,540)
            colors=im.getcolors(256)
            assert colors and all(c[0]==c[1]==c[2] for n,c in colors)
    b.close()
print(len(list(out.glob('*.png'))))
