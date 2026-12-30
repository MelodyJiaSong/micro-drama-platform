"""Map and elevation profile in the same coordinate system as the saved project."""
from html import escape
from math import ceil, floor, hypot
from xml.etree import ElementTree


def settlement_drawing(item):
    layout=item['layout']
    spec=layout['structure']
    doors=spec['links']
    pts=layout['path']
    forms=layout.get('footprints',[])
    west,south,east,north=layout['bounds']
    xs=[v[0] for v in pts]
    ys=[v[1] for v in pts]
    if min(xs)<west or max(xs)>east or min(ys)<south or max(ys)>north:
        raise ValueError('Main route beyond printed site '+spec['instance'])
    scale=min(674/(east-west),474/(north-south))
    x=lambda x:round(368+(x-(east+west)*.5)*scale,2)
    y=lambda y:round(315-(y-(south+north)*.5)*scale,2)
    px=lambda p:(x(p[0]),y(p[1]))
    font='#253e39'
    faded='#47645e'
    lead='#066951'
    orange='#b24820'
    paper='#faf8f2'
    content=[
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="680" viewBox="0 0 1120 680" role="img">',
        '<title>'+escape(item['name'])+' · 总图、标高与通行</title>',
        '<rect width="1120" height="680" fill="'+paper+'"/>',
        '<defs><clipPath id="plan"><rect x="23" y="72" width="696" height="491"/></clipPath></defs>',
        '<g font-family="Microsoft YaHei,PingFang SC,Noto Sans CJK SC,sans-serif">',
    ]
    def txt(u,v,t,size=14,col=font,bold=400,anchor='start',outline=False):
        mode=f' paint-order="stroke" stroke="{paper}" stroke-width="4" stroke-linejoin="round"' if outline else ''
        content.append(f'<text x="{u}" y="{v}" font-size="{size}" fill="{col}" font-weight="{bold}" text-anchor="{anchor}"{mode}>{escape(str(t))}</text>')
    def line(x1,y1,x2,y2,col,width=1,style=''):
        content.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{col}" stroke-width="{width}" {style}/>')
    def circle(u,v,r,col,rim=paper):
        content.append(f'<circle cx="{u}" cy="{v}" r="{r}" fill="{col}" stroke="{rim}" stroke-width="1.25"/>')
    def trace(points,linecolor,thick=1,fill='none',extra='',kind='polyline'):
        data=' '.join(f'{u:g},{v:g}' for u,v in points)
        content.append(f'<{kind} points="{data}" fill="{fill}" stroke="{linecolor}" stroke-width="{thick:g}" stroke-linejoin="round" {extra}/>')
    def area(points,col,width=.79):
        trace(points,'#927d63',width,col,kind='polygon')
    txt(28,43,item['name']+'   /   聚落总图与通行标高',24,bold=700)
    txt(1091,42,spec['instance']+'    ·    v'+item['version']+'     /     单位 m',15,faded,600,'end')
    line(27,59,1094,59,'#9bb2aa')
    line(739,74,739,646,'#adbbb3')
    content.append('<g clip-path="url(#plan)">')
    colors={'land':'#e0e9db','floor':'#efe0c2','water':'#b3d7dd','wall':'#af9a83','road':'#f4e8d5',
            'tree':'#628779','roof':'#d2b28e','deck':'#c89e66','quarry':'#b5b9bb','void':'#849094',
            'ramp':'#fff5d3','stone':'#ded5c4','court':'#f3e5d2','ridge':'#a4a797','stonework':'#b0a38c'}
    for z in layout['zones']:
        a,b,c,d=z['area']
        area([(x(a),y(b)),(x(c),y(b)),(x(c),y(d)),(x(a),y(d))],colors[z['fill']])
    for shape in forms:
        coords=list(map(px,shape['points']))
        if shape.get('width'):
            trace(coords,colors[shape['fill']],max(1,scale*shape['width']))
        else:
            area(coords,colors[shape['fill']])
    grid=next(i*10**n for n in range(-1,4) for i in (1,2,5) if i*10**n*scale>=23)
    for j in range(ceil(west/grid),floor(east/grid)+1):
        u=x(j*grid)
        line(u,y(south),u,y(north),font,.9,'opacity=".13"')
    for j in range(ceil(south/grid),floor(north/grid)+1):
        v=y(j*grid)
        line(x(west),v,x(east),v,font,.9,'opacity=".13"')
    for path in spec['branches']:
        trace(map(px,path['path']),'#3a8a78',2.36,extra='stroke-dasharray="4 3"')
    trace(map(px,pts),paper,5.15)
    trace(map(px,pts),lead,3.041)
    for place in spec['stations']:
        u,v=px(place['xyz'])
        circle(u,v,max(2,min(8,round(place['radius']*scale,2))),'#c9f6dc',lead)
    busy=[(25,72,62,145)]
    def touches(rect):
        a,b,c,d=rect
        return any(v1<c and v3>a and v2<d and v4>b for v1,v2,v3,v4 in busy)
    # Leaders move tightly spaced gate numbers apart without moving their surveyed opening.
    markers=[]
    for i,t in enumerate(doors,1):
        u,v=px(t['xyz'])
        for dx,dy in ((0,0),(21,-14),(22,15),(-21,-16),(-21,16),(0,27),(0,-28),(40,0),(-40,0),(0,43),(0,-44)):
            a,b=u+dx,v+dy
            r=(a-11,b-11,a+11,b+11)
            if not touches(r) and 34<a<707 and 84<b<550:break
        busy.append(r)
        markers.append((a,b,i))
        if dx or dy:line(u,v,a,b,orange,1.23)
        circle(u,v,3.7,orange)
    labels=layout.get('legends') or [(a['name'],a['xyz']) for a in layout['anchors']]
    for title,p in labels:
        u,v=px(p)
        width=len(title)*13.168+5
        ok=False
        for dist in (4,17,34,49,67,82,99):
            for dx,dy in ((16,-dist),(14,dist+9),(-width-17,-dist),(-width-16,dist+8),(-width*.5,-dist-19),(-width*.5,dist+24)):
                a,b=round(u+dx,1),round(v+dy,1)
                r=(a-4,b-15,a+width+4,b+6)
                if r[0]<27 or r[2]>711 or r[1]<79 or r[3]>555 or touches(r):continue
                busy.append(r)
                line(u,v,max(a,min(a+width,u)),b-4,'#514735',.91)
                circle(u,v,2.813,'#504638')
                txt(a,b,title,13.113,'#382f26',600,outline=True)
                ok=True
                break
            if ok:break
        if not ok:raise ValueError('No label position for '+title+' in '+item['name'])
    # Several anchors refer to the centre of a portal. Its number must stay on top of the leader.
    for a,b,i in markers:
        circle(a,b,9.916,orange)
        txt(a,b+4.08,i,11.8,'#fff',700,'middle')
    content.append('</g>')
    txt(44,89,'北',13,bold=700,anchor='middle',outline=True)
    content.append('<path d="M44 96 L36 127 L44 122 L52 127Z" fill="'+font+'" stroke="'+paper+'"/>')
    txt(762,91,'通行口的净宽、净高与标高',17,bold=700)
    txt(1088,91,'m',14,faded,600,'end')
    txt(785,116,'位置',13,faded)
    txt(1018,116,'宽 × 高',13,faded,400,'end')
    txt(1088,116,'标高',13,faded,400,'end')
    lines=ceil(len(layout['districts'])/2)
    spacing=min(29,(270-22*(lines-1))/max(1,len(doors)))
    if spacing<18:raise ValueError('Need a second printed door schedule')
    for j,t in enumerate(doors):
        v=139+j*spacing
        if j%2==0:content.append(f'<rect x="755" y="{v-16}" width="339" height="21" fill="#efede6"/>')
        txt(771,v,j+1,12,orange,700,'middle')
        txt(786,v,t['name'],13.6)
        txt(1018,v,f"{t['width']:.2f} × {t['height']:.2f}",13.6,anchor='end')
        txt(1088,v,f"{t['xyz'][2]:.2f}",13.6,anchor='end')
    v=144+len(doors)*spacing
    line(757,v,1094,v,'#b5c4bc')
    txt(760,v+26,'主路纵剖',16,bold=700)
    walk=item['blender']['access']
    txt(1089,v+26,f"{walk['length_m']:g} m   ·   {walk['n']} 个采样点",13,faded,500,'end')
    low=min(p[2] for p in pts)
    high=max(p[2] for p in pts)
    def ordinate(z):return round(v+106-54*(z-low)/max(high-low,.1),2)
    for level in [low,high]:
        yy=ordinate(level)
        txt(798,yy+4,f'{level if abs(level)>=.05 else 0.:.1f}',12,faded,500,'end')
        line(806,yy,1087,yy,'#b8c3b9',.94,'stroke-dasharray="3 2"')
    dist=[0.]
    for a,b in zip(pts,pts[1:]):
        dist.append(dist[-1]+hypot(*(u-v for u,v in zip(a,b))))
    profile=[(806+281*d/dist[-1],ordinate(p[2])) for d,p in zip(dist,pts)]
    trace([(806,v+111),*profile,(1087,v+111)],'none',0,'#d9e7df')
    trace(profile,lead,2.29)
    circle(*profile[0],3.69,lead)
    circle(*profile[-1],3.69,lead)
    txt(806,v+128,'起点',12,faded)
    txt(1087,v+128,'终点',12,faded,400,'end')
    rest=v+159
    if rest<565:
        txt(760,rest,'分区',15,bold=700)
        for j,district in enumerate(layout['districts']):
            u=764+(j%2)*171
            ty=rest+25+(j//2)*22
            if ty<600:txt(u,ty,district['name'],13.5,faded)
    line(752,609,1094,609,'#a6b8af')
    txt(760,631,f"静态通行包络  {walk['test_width_m']:g} × {walk['test_height_m']:g} m",14,bold=500)
    txt(760,653,'同一坐标系    /    东 +X     北 +Y     上 +Z',13,faded)
    line(26,574,716,574,'#b6c3b9')
    bar=grid*3
    line(37,597,37+bar*scale,597,font,2.6)
    for j in range(4):line(37+j*grid*scale,588,37+j*grid*scale,601,font,1.43)
    txt(47+bar*scale,601,f'{bar:g} m',13)
    txt(707,601,f'方格边长 {grid:g} m    /    各层叠合投影',13,faded,400,'end')
    line(37,634,72,634,lead,2.945)
    txt(83,639,'主路',14)
    line(158,634,193,634,'#3a8a78',2.54,'stroke-dasharray="5 3"')
    txt(204,639,'支路',14)
    circle(285,634,6,'#c9f6dc',lead)
    txt(298,639,'转身位',14)
    circle(401,634,7,orange)
    txt(415,639,'通行口',14)
    txt(707,639,'标高按脚下踏面计算',13,faded,400,'end')
    content.append('</g></svg>')
    result='\n'.join(content)+'\n'
    ElementTree.fromstring(result)
    return result.encode('utf8')
