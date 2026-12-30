"""实景的第二层尺度。石层方向跟着坡折，山径中段留土，边带积叶与草丛。"""
from atelier import *
from finish import linear,simple
from timber import D,R,TILES,rise
from tiles import lost
from grove import vec
def earthwear():
    # 以米制噪声扰动潮湿路肩。保留原四张物理纹理及几何遮蔽。
    m=MAT['泥路与高草'];tree=m.node_tree
    b=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    def new(kind,x,y):
        ob=tree.nodes.new('ShaderNode'+kind);ob.location=(x,y);return ob
    p=new('NewGeometry',-930,2000)
    noise=new('TexNoise',-706,1998);noise.label='雨后潮斑 · 米制'
    noise.inputs['Scale'].default_value=1.73
    noise.inputs['Detail'].default_value=9;noise.inputs['Roughness'].default_value=.706
    tree.links.new(p.outputs['Position'],noise.inputs[0])
    res=new('MapRange',-335,1922)
    res.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate([.422,.619,.009,.153],1):res.inputs[i].default_value=v
    tree.links.new(noise.outputs[0],res.inputs[0])
    path=new('Attribute',-335,1601);path.attribute_name='泥迹'
    factor=new('Math',-119,1891);factor.operation='MULTIPLY'
    tree.links.new(res.outputs[0],factor.inputs[0]);tree.links.new(path.outputs['Fac'],factor.inputs[1])
    mul=new('MixRGB',101,2011);mul.blend_type='MULTIPLY'
    tree.links.new(factor.outputs[0],mul.inputs[0])
    tree.links.new(b.inputs[0].links[0].from_socket,mul.inputs[1])
    mul.inputs[2].default_value=(.262,.229,.171,1)
    tree.links.new(mul.outputs[0],b.inputs[0])
    q=new('Math',53,1641);q.operation='SUBTRACT';q.use_clamp=True
    v=b.inputs['Roughness'].links[0].from_socket
    tree.links.new(v,q.inputs[0]);tree.links.new(factor.outputs[0],q.inputs[1])
    lim=new('Math',322,1651);lim.operation='MAXIMUM';lim.inputs[1].default_value=.485
    tree.links.new(q.outputs[0],lim.inputs[0]);tree.links.new(lim.outputs[0],b.inputs['Roughness'])
    b.inputs['Coat Roughness'].default_value=.454
    tree.links.new(factor.outputs[0],b.inputs['Coat Weight'])
def strata(k):
    f=surface(k)
    # 在山壁而非行走区域生长，每层砾岩都以真实厚度插进山体。
    rng=np.random.default_rng(696201 if k=='hill'else 696202)
    r=random.Random(882 if k=='hill'else 982)
    dx=f.step
    v,u=np.where(f.kind==1)
    y=f.y0+(v+rng.uniform(.1,.9,len(v)))*dx;x=f.x0+(u+rng.uniform(.1,.9,len(v)))*dx
    grady,gradx=np.gradient(f.h,dx)
    Gx=gradx[v,u];Gy=grady[v,u];grade=np.hypot(Gx,Gy);edge=f.d[v,u]
    field=(grade>.28)&(edge>.81)&(edge<5.28)&(grade<6.8)
    if k=='hill':
        hero=((x>26)&(x<60)&(y>-34)&(y<1))|((x<-44)&(y>14))
        field&=~((x<-58)&(y>18)&(y<25))
    else:
        hero=(np.abs(x)<27)&(np.abs(y)<24)
        field&=~(((x>19)&(x<28)&(np.abs(y)<3.8))|((np.abs(x)<8.9)&(y>-12)&(y<14)))
    picks=np.flatnonzero(field&(rng.random(len(x))<np.where(hero,.117,.019)))
    g,out=batch('04 · 草木与山石/断层和根际',1,'rootstone',.011)
    plants,dress=batch('04 · 草木与山石/石缝',1,'soft',smooth=True)
    for i in picks:
        X,Y=float(x[i]),float(y[i]);z=f.sample(X,Y)
        theta=atan2(-float(Gy[i]),-float(Gx[i]))
        outward=vec(theta);layer=vec(theta+pi*.5)
        d=float(f.sample(X,Y,'d'))-.404
        if d<.285 or z<-9:continue
        w=min(d*.64,r.uniform(.282,1.001))
        if w<.158:continue
        depth=w*r.uniform(.385,.76);h=w*r.uniform(.292,.841)
        pitch=.188+.128*cos(.7*X-.3*Y)
        times=r.choices([1,2,3,4],[.36,.325,.216,.099])[0]
        for step in range(times):
            if step:
                h*=r.uniform(.49,.97);w*=r.uniform(.716,1.1);depth*=.877
            a=V((X,Y,z))+layer*(w*r.uniform(-.094,.094))-outward*depth*(.27+.134*step)
            geo=g(r.choices(['崖石','青苔石','旧页岩'],[.588,.207,.205])[0])
            n=r.randint(5,9);head=len(geo.v)
            ring=[]
            offset=r.uniform(0,tau)
            for j in range(n):
                phi=offset+(j+r.uniform(-.2,.2))*tau/n
                ring.append((w*cos(phi)*r.uniform(.79,1.1),depth*sin(phi)*r.uniform(.87,1.16)))
            for facet,fall in [(.85,-.779),(1,-.312),(.94,.312),(.729,.594)]:
                for L,F in ring:
                    top=h*(fall+r.uniform(-.12,.12))+pitch*L+.19*F
                    pt=a+layer*(L*(facet+r.uniform(-.09,.067)))+outward*(F*facet-top*.072)
                    geo.v.append(tuple(pt+V((0,0,top))))
            geo.join(head,n,4,caps=True)
            z+=h*.741
        if r.random()<(.6 if hero[i]else .176):
            for num in range(r.randint(1,3)):
                p=V((X,Y,f.sample(X,Y)))+layer*r.uniform(-w*.24,w*.24)+outward*(depth*.15)
                pts=[p]
                for idx in range(r.randint(5,13)):
                    p=p+layer*r.uniform(-.065,.064)+outward*.034+V((0,0,-r.uniform(.036,.12)))
                    pts.append(p)
                    for sign in (-1,1):
                        v=layer*sign*r.uniform(.064,.156)+outward*.043+V((0,0,-.106))
                        plants(r.choice(['黄绿叶','藤叶','青冈叶'])).leaf(p,v,.043,.008,.22,r.uniform(.4,1.24))
                plants('老根').branch(pts,np.linspace(.006,.0016,len(pts)),5)
    out('沿坡节理');dress('石缝藤')
    stamp(k,'山壁节理',len(picks))
def groundcover(k):
    r=random.Random(51827 if k=='hill'else 9865)
    f=surface(k)
    patches=[(44.,-20.8,13.35,10.41,2464),(55,-24.5,8,5.1,676),(35,-21,12,14,1766),(-4,39.2,6,4,339),(-48,18.6,6.55,5,380),(-60,24,3.5,3.5,160),(-23.55,-11.96,5.2,3.4,280)] if k=='hill'else [(-7.46,-5.8,11.7,9.2,882),(6.9,-1.4,6.8,13.7,582),(17,-1.9,7.,7.,388),(1,15.2,14.,6.,446),(47.6,-43,6.7,6.7,278)]
    if k=='hill':
        patches.extend([(9.3,-24.3,13,8,2182),(17.6,-9.3,11.4,9.3,1776),(40.4,-20.2,10.2,7.6,2534)])
    scrub,flush=batch('04 · 草木与山石/潮坡灌丛',1,'soft',smooth=True)
    total=0
    for a,b,c,d,num in patches:
        for j in range(num):
            x=a+r.uniform(-1,1)*c;y=b+r.uniform(-1,1)*d
            if not f.owner(x,y):continue
            if k=='hill' and min(math.hypot(x-X,y-Y) for X,Y in [(46.52,-24.63),(50.21,-24.753),(-2.34,42.12),(-24.96,-12.48)])<1.16:continue
            if k=='temple' and (abs(x)<6.63 and -.99<y<12.679 or math.hypot(x+13.95,y-5.43)<1.14):continue
            z=f.sample(x,y);near=f.sample(x,y,'d');path=f.sample(x,y,'w')
            if path>.47 or z<-4.46:continue
            if max(abs(f.sample(x+u,y+v)-z) for u,v in [(.22,0),(-.22,0),(0,.22),(0,-.22)])>.7:continue
            knot=clip(.47+.284*sin(x*1.1-y)+.23*cos(y*1.536+x*.44)+.116*cos(y*8.1-x*1.24))
            if r.random()>knot*.77+.081:continue
            high=near>.44
            if not high and path>.12 and r.random()>.38:continue
            if k=='temple'and not high and abs(x)<8.45 and -9<y<1 and r.random()>.22:continue
            total+=1
            size=r.uniform(.377,1.106)if high else r.uniform(.126,.377)*(1-.95*path)
            origin=V((x,y,z-.039))
            for t in range(r.randint(4,7)):
                yaw=r.random()*tau;v=vec(yaw)
                s=size*r.uniform(.61,1.18)
                a0=origin+v*(.029*r.random())
                a1=a0+v*s*r.uniform(.168,.459)+V((0,0,.52*s))
                a2=a1+v*(s*.415)+V((0,0,s*r.uniform(-.14,.37)))
                scrub('新枝').branch((a0,a1,a2),[s*.012,s*.007,.001],4,False)
                for l in range(9):
                    fac=r.uniform(.29,.999)
                    p=a0.lerp(a1,2*fac)if fac<.5 else a1.lerp(a2,2*fac-1)
                    roll=-1 if l%2==0 else 1
                    cut=r.uniform(.071,.153)*(.77+.39*s)
                    shoot=vec(yaw+r.uniform(.3,1.27)*roll,r.uniform(-.493,.578))*cut
                    m=r.choice(['藤叶','藤叶','乌青叶','青冈叶','莎草'])
                    scrub(m).leaf(p,shoot,.307*cut,.021,.18,r.uniform(-.74,.738))
    flush('林缘近地叶');stamp('脊背次生草木',total)
def floorlife(k):
    f=surface(k);r=random.Random(648)
    g,out=batch('04 · 草木与山石/雨后路肩',0,'litter')
    segments=([H_ROUTE,H_HIGH]if k=='hill'else [T_ROUTE])
    for route in segments:
        for p,q in zip(route,route[1:]):
            a=np.array(xy(k,*p));b=np.array(xy(k,*q))
            delta=b-a;dist=np.linalg.norm(delta)
            ortho=np.array([-delta[1],delta[0]])/dist
            for j in range(int((171 if k=='hill'else 76)*dist)):
                s=r.random()
                lateral=(r.random()**.61)*1.571*r.choice([-1,1])
                x,y=a+s*delta+lateral*ortho
                if k=='temple'and (abs(x)<6.44 and y>-1.13 or math.hypot(x+13.945,y-5.426)<.79):continue
                if k=='hill'and x>61.9:continue
                if not f.owner(x,y):continue
                z=f.sample(x,y)
                if z<-3:continue
                u=(f.sample(x+.082,y)-f.sample(x-.082,y))/.164
                v=(f.sample(x,y+.082)-f.sample(x,y-.082))/.164
                if abs(u)+abs(v)>.631:continue
                phi=r.uniform(0,tau)
                L=.011+r.random()**2*r.uniform(.041,.113)
                green=r.random()
                if green<.49:
                    mat=r.choices(['泥石','崖石','碎砾','旧页岩','片岩'],[.45,.168,.195,.068,.119])[0]
                    height=L*r.uniform(.153,.284)
                    rot=Euler((atan2(v,1.),-atan2(u,1),0)).to_matrix()@Matrix.Rotation(phi,3,'Z')
                    g(mat).ball((x,y,z-.28*height),(L,L*r.uniform(.401,.807),height),rot,6,3,.42)
                elif abs(lateral)>.37 or green>.905:
                    L=r.uniform(.052,.151)
                    a1=L*cos(phi);b1=L*sin(phi)
                    gt=r.choices(['枯叶','老叶','碎叶','莎草'],[.236,.352,.318,.094])[0]
                    g(gt).leaf((x,y,z+.0025),(a1,b1,a1*u+b1*v+.004),L*.223,L*.078,.315,r.uniform(-.227,.22))
                if len(g('泥石').f)>63000:out('泥径砂叶')
    out('泥径砂叶')
def ridge_enamel():
    # 旧瓦背上不均匀的斑驳和低处的毛边，非整屋平铺绿色。
    r=random.Random(1488)
    g,end=batch(TILES+'/积苔',0,'inlay',smooth=True)
    for side in [1,-1]:
        for j in range(23):
            y=R+side*(6.498-j*.284)
            for i in range(-28,29):
                x=i*.214
                edge=1-j/22
                if lost(x,y-.14*side):continue
                value=.068+.22*edge**3+.112*sin(1.78*x+.12*y)+.138*cos(.62*x+1.08*y)+.105*sin(3.613*x-y)
                if r.random()>value:continue
                panel=r.choice([0,1,1]);xx=x+panel*.107
                z=rise(xx,y)+(.096 if panel else .029)
                for l in range(r.randint(6,19)):
                    px=xx+r.uniform(-.065,.065);py=y+r.uniform(-.126,.055)*side
                    pz=rise(px,py)+(.098 if panel else .026)+r.uniform(-.011,.006)
                    w=r.uniform(.007,.043)
                    g(r.choice(['苔','瓦衣','藤叶'])).ball((px,py,pz),(w,w*r.uniform(.74,2.43),w*.338),(.19*side,.07,r.uniform(-.52,.61)),6,2,.228)
                if j==0:
                    for l in range(r.randint(3,11)):
                        px=xx+r.uniform(-.041,.041)
                        p=V((px,y+.018*side,z));p1=p+V((0,.066*side,-.067))
                        p2=p1+V((.007,.012*side,-r.uniform(.036,.181)))
                        g('老叶').branch([p,p1,p2],[.005,.004,.0013],4)
                        for m in range(6):
                            g('藤叶').leaf(p1.lerp(p2,m/6),(.019*cos(m),.025*sin(m),-.043),.012,.004,.36,.15*m)
    end('檐际藓痕')
def enrich(k):
    earthwear()
    simple('旧页岩','3e413f','7a7561',9,.678,pore=.0078)
    simple('藤叶','1b281b','525e2c',9,.445,pore=.00034,coat=.076,sub=.175)
    simple('老叶','31241a','695033',12,.554,pore=.00071)
    simple('碎叶','3c311e','80562c',19,.586,pore=.00045)
    strata(k);groundcover(k);floorlife(k)
    if k=='temple':
        simple('瓦衣','514c2c','968743',21,.809,pore=.0034)
        ridge_enamel()
    stamp('风化与近地层完毕')
