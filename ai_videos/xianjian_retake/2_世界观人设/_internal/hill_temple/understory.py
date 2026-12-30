"""近景草、蕨、落叶、石芯及林地。用真实立体枝叶、地面材质和几何遮蔽配合。"""
from grove import *
LOW='04 · 草木与山石'
GR=LOW+'/莎草'
STO=LOW+'/岩体'
LX=LOW+'/落叶'
FERN=LOW+'/蕨与小花'
def palette_field(k):
    field=surface(k)
    n,m=field.h.shape
    jj,ii=np.where(field.kind==1)
    x=field.x0+(ii+.5)*field.step;y=field.y0+(jj+.5)*field.step
    arr=np.random.default_rng(664459 if k=='temple'else 888543)
    X=x+arr.uniform(-.45,.45,len(x))*field.step
    Y=y+arr.uniform(-.45,.45,len(x))*field.step
    dist=field.d[jj,ii]
    path=field.w[jj,ii]
    grade=np.hypot(field.h[jj,ii+1]-field.h[jj,ii],field.h[jj+1,ii]-field.h[jj,ii])/field.step
    reg=(grade<2.05)
    u=(ii*3+jj*7).astype('f')
    variation=np.clip(.601+np.sin(x*1.28-y*.87)*.168+.151*np.cos(2*y+x*1.686)+.136*np.sin(y*.478*x*.061)+.104*np.cos(1.663*x+.98*y),.22,1.28)
    sites=[]
    if k=='temple':
        reg&=~((np.abs(X)<6.56)&(Y>-.997)&(Y<12.316))
        reg&=(np.hypot(X+13.945,Y-5.426)>.703)
        sites=[(0,-3.5,15),(-11,1,8.4),(8,2,11),(21,-1,6.3),(49.231,-42.7,5.6),(0,-11,12)]
    else:
        sites=[(*xy(k,*p),r) for p,r in [((151,58),14.81),((164,62),9.18),((93,-22),6.39),((64,48),6.54),((17,1),7.142),((176,64),5.18),((152,51),7.5)]]
    detail=np.minimum.reduce([np.hypot(X-x0,Y-y0)/rad for x0,y0,rad in sites])
    pro=np.clip((1.48-detail)*1.95,.0,1.)
    return field,arr,X,Y,path,dist,reg,pro,variation,grade
def turf(data):
    f,arr,X,Y,path,dist,reg,pro,var,grade=data
    r=random.Random(73200)
    density=(.184+1.26*pro)*var*(.995-.995*path**.63)*reg*(grade<1.235)
    top=(density>arr.random(len(pro)))
    g,flush=batch(GR,1,'soft')
    count=0
    for j in np.flatnonzero(top):
        x,y=float(X[j]),float(Y[j])
        z=f.sample(x,y)
        detail=float(pro[j]);scale=float(var[j])**1.4
        le=r.uniform(.128,.391)*scale*(.87+.471*(dist[j]>.115))+.049
        if abs(x)<17 and f.key=='temple':le*=.886
        if path[j]>.36:le*=.457
        le=float(le)
        if detail<.33:le*=1.39
        count+=1
        blades=r.randint(11,21) if detail>.43 else r.randint(5,9)
        dark=r.choice(['莎草','青冈叶','莎草'])
        light=r.choice(['新禾','黄绿叶','草穗','新禾','莎草'])
        for i in range(blades):
            a=r.uniform(0,tau);dx=cos(a);dy=sin(a);radius=r.random()**.57*.149
            x0=x+dx*radius;y0=y+dy*radius
            z0=(f.sample(x0,y0)if detail>.41 else z)-.022
            w0=r.uniform(.0023,.0085)*(1 if detail>.33 else 1.85)
            wx,wy=-w0*dy,w0*dx
            q=le*r.uniform(.56,1.176);bend=r.uniform(.18,1.423)
            endx=x0+dx*bend*q;endy=y0+dy*bend*q
            m=g(dark if r.random()<.68 else light)
            init=len(m.v)
            if detail>.43:
                midx=x0+dx*bend*q*.266;midy=y0+dy*bend*q*.266
                tip=z0+q*(1.02-bend*bend*.411)
                midz=z0+q*.556
                m.v.extend([(x0-wx,y0-wy,z0),(x0+wx,y0+wy,z0),(midx+wx*.677,midy+wy*.677,midz),(midx-wx*.677,midy-wy*.677,midz),(endx,endy,tip)])
                m.f.extend([(init,init+1,init+2,init+3),(init+3,init+2,init+4)])
            else:
                m.v.extend([(x0-wx,y0-wy,z0),(x0+wx,y0+wy,z0),(endx,endy,z0+q)])
                m.f.append((init,init+1,init+2))
        if detail>.35 and r.random()<.057 and le>.107:
            ph=(x+.183,y+.088,z+le*1.67)
            g('新禾').pole((x,y,z),ph,.0017,.00071,4,False)
            g('草穗').pole(ph,(ph[0]+.023,ph[1]+.037,ph[2]+.058),.007,.0021,5,False)
        if count%1800==0:flush('地被%02d'%(count//1800))
    flush('高草')
    stamp('草簇',count)
def fiddle(data):
    f,arr,X,Y,path,dist,reg,pro,var,grade=data
    r=random.Random(92834)
    inds=np.flatnonzero((var>.468)&reg&(path<.25)&(pro>.38)&(arr.random(len(pro))<(.011 if f.key=='temple'else .021)))
    g,flush=batch(FERN,1,'soft',smooth=True)
    for ii,j in enumerate(inds):
        x,y=float(X[j]),float(Y[j])
        z=f.sample(x,y)-.034
        if f.key=='temple' and x<5 and y<0 and r.random()<.48:continue
        L=r.uniform(.266,.596)
        for k in range(6 if L<.4 else 10):
            a=k*2.3998+r.uniform(-.3,.3)
            outward=vec(a);across=vec(a+pi/2)
            d=outward*L*r.uniform(.56,1.25);reach=L*r.uniform(.47,.938)
            def pos(t):return V((x,y,z))+d*(t**1.76)+V((0,0,reach*sin(t*2.286)))
            m=r.choice(['蕨叶','莎草','青冈叶','蕨叶'])
            g(m).branch([pos(t/8)for t in range(9)],[.0028*(1-t/13) for t in range(9)],4,False)
            for l in range(3,15):
                t=l/15
                for side in (-1,1):
                    delta=across*side*(L*(.038+.159*sin(t*pi)**1.043))
                    v=delta+outward*(.031+.021*(1-t))
                    tip=v+V((0,0,.011*sin(2*a+l)))
                    a0=pos(t+(side+1)/94)
                    if L>.417:g(m).leaf(a0,tip,.009,.008,.21,.18*side)
                    else:
                        w=outward*.009
                        g(m).add([a0,a0+tip*.38+w,a0+tip,a0+tip*.56-w],[(0,1,2,3)])
        if ii%47==0:flush('檐崖蕨%02d'%ii)
    flush('岩背蕨')
    # 小花不在药草近旁重复成主角
    g,flush=batch(FERN,0,'soft',smooth=True)
    for j in np.flatnonzero(reg&(path<.39)&(pro>.32)&(var>.73)&(arr.random(len(pro))<.016)):
        x,y=float(X[j]),float(Y[j])
        if f.key=='hill' and any(math.hypot(x-a,y-b)<.92 for a,b in [xy('hill',*q) for q in CULTIVARS.values()]):continue
        mat=r.choices(['白瓣','粉瓣','蕊黄'],weights=[.8,.13,.07])[0]
        for m in range(r.randint(2,7)):
            pt=V((x,y,f.sample(x,y)-.013))
            top=pt+V((r.uniform(-.137,.137),r.uniform(-.136,.134),r.uniform(.158,.315)))
            g('新枝').pole(pt,top,.0018,.00092,4,False)
            flower(g,top,mat,r.uniform(.585,1.021),r)
    flush('林缘零星野花')
    stamp('蕨株',len(inds))
def clasts(data):
    f,arr,X,Y,path,dist,reg,pro,var,grade=data
    r=random.Random(51211)
    g,flush=batch(STO,1,'rootstone',.021)
    # 轮廓不齐的五棱、七棱、八棱页岩
    def piece(p,s,rad,angle,mat,huge=False):
        n=r.choice([5,6,7,8])
        c,sn=cos(angle),sin(angle)
        block=g(mat)
        start=len(block.v)
        # 东南山嘴有内凹面。把页岩脚接回岩体，防止薄块沿坡外挑。
        sink=f.key=='temple' and 26.6<p[0]<33 and -31.4<p[1]<-24.89
        rings=[(.68,-.58),(1,-.03),(.78,.34),(.53,.57)] if huge else [(.714,-.411),(1.015,.077),(.562,.391)]
        vecs=[(u*r.uniform(.85,1.1),v*r.uniform(.764,1.23))for u,v in circle(n)]
        lean=r.uniform(-.34,.46)
        for scale,h in rings:
            for u,v in vecs:
                a=(u*scale+lean*h+r.uniform(-.044,.034))*rad;b=(v*scale+r.uniform(-.053,.032))*s
                z=(h+u*.184+v*.12+r.uniform(-.115,.083))*s
                xx,yy=p[0]+a*c-b*sn,p[1]+a*sn+b*c
                ground=f.sample(xx,yy) if sink else None
                zz=p[2]+z
                if sink:
                    zz=min(zz,ground+.092*rad-.047)
                    if h<-.39:zz=min(ground-.346*rad,zz)
                block.v.append((xx,yy,zz))
        block.join(start,n,len(rings),caps=True)
    for j in np.flatnonzero((dist>.68)&(dist<6.8)&(arr.random(len(pro))<(.053+.153*pro))):
        x,y=float(X[j]),float(Y[j]);d=float(dist[j])
        z=f.sample(x,y)
        if f.key=='temple' and (abs(x)<10 and -9<y<14):continue
        if f.key=='hill' and x<-58 and 19<y<26.21:continue
        if r.random()<.592 or grade[j]>2:continue
        rad=min(d*.58,r.uniform(.122,1.112))*min(1.,abs(d)/1.7+.268)
        a=r.uniform(0,tau)
        piece((x,y,z-.177*rad),rad*r.uniform(.41,.871),rad,a,r.choices(['青苔石','崖石','片岩'],[.072,.756,.172])[0],True)
    for stone in flush('分层岩块'):
        for mod in stone.modifiers:
            if mod.type=='BEVEL':mod.segments=2;mod.harden_normals=True
    g,flush=batch(STO,1,'roots')
    sel=np.flatnonzero(((reg|(grade<1.28))&(pro>.13)&(dist<.7)&(arr.random(len(pro))<.184)))
    for j in sel:
        x,y=float(X[j]),float(Y[j])
        if f.key=='temple'and (not reg[j]or (abs(x)<1.618 and -2.21<y<0)):continue
        z=f.sample(x,y)
        rad=.033+r.random()**2*(.077 if path[j]<.56 else .079)
        if path[j]>.29:rad*=.611
        piece((x,y,z-.023),rad*.811,rad,r.uniform(0,tau),r.choice(['片岩','泥石','崖石','碎砾']))
    flush('泥里石芯')
    g,flush=batch(STO,0,'litter')
    for j in np.flatnonzero(reg&(pro>.516)&(arr.random(len(pro))<.17)):
        x,y=float(X[j]),float(Y[j])
        for i in range(5):
            a=x+r.uniform(-.096,.11);b=y+r.uniform(-.08,.11);z=f.sample(a,b)
            rad=r.uniform(.006,.029)
            piece((a,b,z-.002),rad*.68,rad,r.random()*tau,r.choice(['片岩','泥石','碎砾']))
    flush('散砾')
    stamp('石芯',len(sel))
def litter(data):
    f,arr,X,Y,path,dist,reg,pro,var,grade=data
    r=random.Random(2250)
    g,out=batch(LX,0,'litter')
    for j in np.flatnonzero(reg&(pro>.285)&(grade<.48)&(arr.random(len(pro))<(.12 if f.key=='hill'else .053))):
        x,y=float(X[j]),float(Y[j]);z=f.sample(x,y)
        a=r.uniform(0,tau);length=r.uniform(.043,.138)
        w=vec(a)*length
        w.z=f.sample(x+w.x,y+w.y)-z
        g(r.choices(['枯叶','莎草','草穗','黄绿叶'],[.66,.135,.058,.147])[0]).leaf((x,y,z+.0012),w,length*.248,.012,.242,r.uniform(-.33,.33))
        if r.random()<.046:
            d=vec(a+.382)*.283
            g('老根').branch([(x,y,z+.003),(x+w.x,y+w.y,z+w.z+.008),(x+d.x,y+d.y,f.sample(x+d.x,y+d.y)+.006)],[.006,.007,.002],6)
    out('卷叶与枯枝')
def cover(k):
    a=palette_field(k)
    turf(a);clasts(a);fiddle(a);litter(a)
    from botany import meadow
    meadow(a)
    stamp('坡面植被')
