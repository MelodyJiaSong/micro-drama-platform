"""Portable scale drawing built from the same metre coordinates as the editable scene."""
from html import escape
import json
from pathlib import Path
from math import ceil, floor
from xml.etree import ElementTree


def drawing(item):
    layout=item['layout']
    if layout.get('districts'):
        from settlement_plan import settlement_drawing
        return settlement_drawing(item)
    spec=layout['structure']
    portals=spec['links']
    # Walkable focus, plus a margin for the whole building and every departure/arrival point.
    pts=layout['path']+[q for b in spec['branches'] for q in b['path']]
    for r in spec['rooms']:
        if r['kind']!='outdoor':
            pts.extend([r['bounds'][:3],r['bounds'][3:]])
    pts.extend(p['xyz'] for p in layout['anchors']+layout['ports'])
    x0,y0=(floor(min(p[k] for p in pts))-2 for k in range(2))
    x1,y1=(ceil(max(p[k] for p in pts))+2 for k in range(2))
    scale=min(676/(x1-x0),516/(y1-y0))
    def x(n):return round(374+(n-(x0+x1)/2)*scale,2)
    def y(n):return round(338-(n-(y0+y1)/2)*scale,2)
    svg=[
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="680" viewBox="0 0 1120 680" role="img">',
        '<title>'+escape(item['name'])+' · 通路与开口校核图</title>',
        '<rect width="1120" height="680" fill="#faf8f2"/>',
        '<defs><clipPath id="map"><rect x="27" y="72" width="701" height="535"/></clipPath></defs>',
        '<g font-family="Microsoft YaHei,PingFang SC,Noto Sans CJK SC,sans-serif" fill="#223c39">',
    ]
    def tx(u,v,text,size=15,color='#223c39',weight=400,anchor='start'):
        svg.append(f'<text x="{u}" y="{v}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(text))}</text>')
    def line(a,b,c,d,color,width=1,style=''):
        svg.append(f'<path d="M{a} {b}L{c} {d}" stroke="{color}" stroke-width="{width}" {style}/>')
    def dot(a,b,r,fill,stroke='#faf8f2'):
        svg.append(f'<circle cx="{a}" cy="{b}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    tx(32,43,item['name']+'   ·   通路与开口',25,weight=700)
    tx(1088,41,spec['instance']+'    /    v'+item['version']+'    /    m',16,'#416f65',600,'end')
    line(32,60,1088,60,'#a6b8af')
    svg.append('<g clip-path="url(#map)">')
    colors={'land':'#e1eadb','floor':'#ede0ca','water':'#b9dbde','wall':'#ad9d88'}
    for z in layout['zones']:
        a,b,c,d=z['area']
        w,h=abs(x(c)-x(a)),abs(y(b)-y(d))
        svg.append(f'<rect x="{min(x(a),x(c))}" y="{min(y(d),y(b))}" width="{w}" height="{h}" fill="{colors[z["fill"]]}" stroke="#afa997" stroke-width="0.8"/>')
    for i in range(x0,x1+1):
        line(x(i),y(y0),x(i),y(y1),'#335647',.6,'opacity=".13"')
    for j in range(y0,y1+1):
        line(x(x0),y(j),x(x1),y(j),'#335647',.6,'opacity=".13"')
    for r in spec['rooms']:
        if r['kind']=='outdoor':continue
        a,b,_,c,d,_=r['bounds']
        svg.append(f'<rect x="{x(a)}" y="{y(d)}" width="{x(c)-x(a)}" height="{y(b)-y(d)}" fill="none" stroke="#513f30" stroke-width="2.2"/>')
    for z in layout['zones']:
        a,b,c,d=z['area']
        if x(c)-x(a)>len(z['name'])*14+8 and y(b)-y(d)>19:
            u,v=max(x(a)+5,x(x0)+3),max(y(d)+15,y(y1)+14)
            if u+len(z['name'])*13<x(c) and v<y(b)-2:tx(u,v,z['name'],13,'#34433c')
    for path in [layout['path']]+[b['path'] for b in spec['branches']]:
        points=' '.join(f'{x(p[0])},{y(p[1])}' for p in path)
        svg.append(f'<polyline points="{points}" stroke="#157662" stroke-width="3.6" fill="none" stroke-dasharray="6 4"/>')
    for p in spec['stations']:
        a,b,_=p['xyz']
        dot(x(a),y(b),round(p['radius']*scale,2),'#b5e4d5','#157662')
    for i,t in enumerate(portals):
        a,b,_=t['xyz']
        r=t['width']/2
        dx,dy=(0,r) if t['axis']=='X' else (r,0)
        line(x(a-dx),y(b-dy),x(a+dx),y(b+dy),'#b84922',5)
        dot(x(a),y(b),11,'#b84922')
        tx(x(a),y(b)+4,i+1,12,'#ffffff',700,'middle')
    svg.append('</g>')
    tx(58,99,'北',15,anchor='middle',weight=700)
    svg.append('<path d="M58 105L48 137L58 131L68 137Z" fill="#223c39"/>')
    line(748,84,748,609,'#bdc9bd')
    tx(777,102,'开口净宽 × 净高',19,weight=700)
    for i,t in enumerate(portals):
        v=135+i*31
        dot(787,v-5,11,'#b84922')
        tx(787,v-1,i+1,12,'white',700,'middle')
        tx(808,v,t['name'],15)
        tx(1088,v,f"{t['width']:g} × {t['height']:g} m",15,anchor='end')
    v=154+len(portals)*31
    line(777,v,1088,v,'#bdc9bd')
    tx(777,v+31,'门洞与人体通行包络',18,weight=700)
    gate=min(portals,key=lambda g:g['width'])
    path=item['blender']['access']
    high=path['test_height_m']
    wide=path['test_width_m']
    fac=min(175/gate['height'],245/gate['width'])
    cx,base=933,v+232
    w,h=gate['width']*fac,gate['height']*fac
    svg.append(f'<rect x="{cx-w/2}" y="{base-h}" width="{w}" height="{h}" fill="#f5eadb" stroke="#614b39" stroke-width="3"/>')
    svg.append(f'<rect x="{cx-wide*fac/2}" y="{base-high*fac}" width="{wide*fac}" height="{high*fac}" fill="#acd9c8" stroke="#157662" stroke-dasharray="5 4"/>')
    dot(cx,base-fac*1.59,fac*.108,'#225649','#225649')
    for a,b,c,d in [(0,1.45,0,.82),(-.224,.946,-.161,1.36),(-.161,1.36,.161,1.36),(.161,1.36,.224,.946),(-.14,0,0,.91),(.14,0,0,.91)]:
        line(cx+a*fac,base-b*fac,cx+c*fac,base-d*fac,'#225649',max(2,fac*.092),'stroke-linecap="round"')
    line(778,base+2,1088,base+2,'#776a55',1.8)
    tx(cx,base+26,gate['name']+'   /   1.70 m 比例尺',14,anchor='middle')
    tx(cx,base+48,f'绿色通行包络 {wide:g} × {high:g} m',14,'#157662',500,'middle')
    tx(778,568,'主体剖面与坐标以 Blender 工程为准',14,'#536760')
    tx(778,592,'图中各层沿垂直方向投影到同一平面',14,'#536760')
    line(32,618,1088,618,'#a6b8af')
    line(38,647,38+3*scale,647,'#253c3a',3)
    for k in range(4):line(38+k*scale,640,38+k*scale,650,'#253c3a',2)
    tx(49+3*scale,652,'3 m',14)
    line(292,646,335,646,'#157662',3,'stroke-dasharray="6 4"')
    tx(348,651,'检测路径',15)
    dot(471,646,8,'#b5e4d5','#157662')
    tx(489,651,'转身位置',15)
    tx(1088,651,'平面每格 1 m     /     北 +Y     东 +X     上 +Z',15,anchor='end')
    svg.append('</g></svg>')
    content='\n'.join(svg)+'\n'
    ElementTree.fromstring(content)
    return content.encode('utf8')


def preview(plan,web,sha,check):
    """An inline technical drawing for the reader, exported to a same-origin PNG.

    Preserve the vector source in the offline book. No project media policy changes.
    This diagram is excluded from the gallery, image requests and photographic counts.
    """
    from PIL import Image
    digest=sha(plan)
    out=web/(plan.stem+'_plan.png')
    note=plan.parent/'_internal'/'plan_preview.json'
    if note.is_file() and out.is_file():
        known=json.loads(note.read_text('utf8'))
        if known['source']==digest and known['sha256']==sha(out):
            with Image.open(out) as im:
                if im.format!='PNG' or im.size!=(1680,1020):
                    raise ValueError('Incorrect plan proof size '+str(out))
                im.verify()
            return dict(file=out.name,sha256=known['sha256'])
    if check:raise ValueError('Missing or stale plan projection '+str(out))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        exe=next(path for path in (Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),
                 Path(p.chromium.executable_path)) if path.is_file())
        browser=p.chromium.launch(executable_path=str(exe),headless=True,timeout=150000)
        try:
            tab=browser.new_page(viewport={'width':1120,'height':680},device_scale_factor=1.5,
                                 java_script_enabled=False,offline=True)
            tab.set_default_timeout(120000)
            tab.set_content('<!doctype html><meta charset="utf-8"><style>body{margin:0}</style>'+plan.read_text('utf8'))
            data=tab.screenshot(type='png')
        finally:
            browser.close()
    tmp=out.with_suffix('.png.tmp')
    tmp.write_bytes(data)
    with Image.open(tmp) as im:
        if im.size!=(1680,1020):raise ValueError('Incorrect diagram size')
        im.verify()
    tmp.replace(out)
    record=dict(source=digest,sha256=sha(out),purpose='technical_scale_drawing')
    note.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    return dict(file=out.name,sha256=record['sha256'])
