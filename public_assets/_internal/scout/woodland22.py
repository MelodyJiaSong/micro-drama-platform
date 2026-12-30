"""金叶栖庭。树干接缝、支撑、灯盏、书案和林缘都和五座环台共用世界坐标。"""
from math import sin,cos,pi,tau,sqrt
from random import Random
from mathutils import Vector
from settlement import Kit,station
from blocks import sides,loop
from dressing import crock,lathe
from palette import rgb
from surfaces import Graph


def radial(p,r,t,z):
    return (p[0]+r*cos(t),p[1]+r*sin(t),z)


def detail_leaf(k,start,a,rise,length,width,mat):
    p=Vector(start)
    branch=Vector((cos(a)*length,sin(a)*length,rise))
    tangent=Vector((-sin(a),cos(a),.13*cos(3*a)))*width
    stem=p+branch*.394
    tip=p+branch
    k.poly(mat,[p,stem+tangent,stem+Vector((0,0,width*.31)),tip,stem-tangent],
           [(0,1,2),(2,1,3),(4,2,3),(4,0,2)])


def pendant(k,at,z,h=.77,size=.211,lit=True):
    """Suspended lamphouse with tapered metal ribs and an actual fixing."""
    t=z-h
    k.rod(at(0,0,t+size*.79),at(0,0,z+.027),size*.092,'bronze',6)
    k.rod(at(0,0,t-size),at(0,0,t+size),size*.721,'amber' if lit else 'glaze',8,size*.844)
    for sign in (-1,1):
        v=t+sign*size*.979
        k.rod(at(0,0,v-.047),at(0,0,v+.045),size*1.069,'bronze',8)
        k.rod(at(0,0,v),at(0,0,v+sign*size*.688),size*1.033,'wood',8,size*.147)
        for a in loop(8):
            k.rod(at(cos(a)*size*.993,sin(a)*size*.993,v),at(cos(a)*size*.922,sin(a)*size*.922,t),.0142,'iron',5)


def bark(s,p,r,tiers,radii):
    """Narrow channels follow the same varying radii as the load-bearing central stem."""
    k=Kit(s,'生长裂谷、地衣与根瘤')
    tips=Kit(s,'树皮薄层')
    rng=Random(round(4782+257*p[0]+47*p[1]))
    ur=rng.uniform
    n=len(radii)
    for i in range(n):
        t=i*tau/n
        # Rows are shared by neighbours so no light passes through the bark.
        rows=[]
        for j,((z0,d0),(z1,d1)) in enumerate(zip(tiers,tiers[1:])):
            def edge(a,b):
                return Vector(radial(p,r*radii[a%n]*tiers[b][1]*(1+.026*cos(9*a*tau/n+b*.4)),a*tau/n+b*.027,tiers[b][0]))
            count=int((z1-z0)*3.1)+2
            for m in range(count):
                f=m/count
                pt=edge(i,j).lerp(edge(i,j+1),f)
                nb=edge(i+1,j).lerp(edge(i+1,j+1),f)
                z=pt.z
                drift=.373+.135*sin(z*2.729+t*15.33)+.086*cos(z+.7*i)
                normal=Vector((cos(t+.027*(j+f)),sin(t+.027*(j+f)),0))
                deep=(.047+.016*sin(6*t+2.587*z)+.017*cos(i*1.721+z*1.736))*r
                rows.append((pt-normal*.008,pt.lerp(nb,drift*.69)+normal*deep*.714,
                             pt.lerp(nb,drift)+normal*deep,pt.lerp(nb,drift+.13)+normal*deep*.422,
                             nb-normal*.006))
                if ur(0,1)<.17 and z>0:
                    centre=pt.lerp(nb,drift)+normal*deep
                    for q in range(6):
                        a=t+ur(-1.511,1.499)
                        scale=ur(.047,.093)
                        at=centre+Vector((ur(-.039,.039),ur(-.04,.04),ur(-.106,.114)))
                        detail_leaf(tips,at,a,scale*.33,scale,scale*.466,
                                    rng.choice(['lichen','moss','lichen','greyfern']))
        for j,(first,last) in enumerate(zip(rows,rows[1:])):
            for m in range(4):
                pts=[first[m],first[m+1],last[m+1],last[m]]
                k.poly(('rind','bark','rind','bark')[m] if (i+j)%7 else 'greybark',pts,[(0,1,2,3)])
        if i%6==1:
            # Buttress roots fan out below the lower collar.
            for v in [-1,1]:
                ends=[]
                for m in range(9):
                    f=m/8
                    w=r*(.86+1.448*f**1.828)
                    a=t+.23*v*f+.053*sin(3*f+v)
                    ends.append(radial(p,w,a,-.114+(1-f)**1.735*3.154))
                for j,(start,end) in enumerate(zip(ends,ends[1:])):
                    k.rod(start,end,r*(.179-.019*j),'bark' if i%2 else 'rind',7,r*(.16-.019*j))
    k.finish()
    tips.finish(0,True)


def vines(detail,p,t,r,h,seed,drop):
    rng=Random(seed)
    for b in range(12):
        a=t+rng.uniform(-1.171,1.171)/r
        n=int(rng.uniform(.21,1)*drop/.122)+3
        prev=radial(p,r-.037,a,h+.111)
        for j in range(n):
            low=radial(p,r+.117+.059*sin(j*.46),a+.012*sin(j*.68+seed),h-.122*j)
            detail.rod(prev,low,.014,'forest',4)
            for sign in (-1,1):
                b1=a+sign*rng.uniform(.11,1.634)
                detail_leaf(detail,low,b1,rng.uniform(-.174,.129),rng.uniform(.128,.267),rng.uniform(.052,.118),
                            rng.choice(['leaf','sunleaf','fern','forest','fern']))
                if (j+b)%7==3:
                    detail.rod(low,(low[0]+.04,low[1],low[2]+.08),.043,'heather',5,.012)
            prev=low


def braces(s,p,r,z,stem,openings):
    """Secondary knees follow the radial girders. Lamps hang clear of landings."""
    k=Kit(s,'弧撑、楔木、拉杆与廊灯')
    detail=Kit(s,'藤叶披垂')
    for j in range(16):
        a=tau*j/16
        for v in (-1,1):
            arc=[]
            for m in range(10):
                f=m/9
                rad=stem*.89+(r*.866-stem*.89)*f**1.347
                angle=a+.137*v*f
                point=radial(p,rad,angle,z-.658-3.176*(1-f)**1.824)
                arc.append(point)
            k.strip(arc,.174,.238,'cedar')
            k.rod(arc[6],radial(p,r*.717,a+v*.11,z-.532),.035,'bronze',7)
        for depth in [.72,3.997]:
            k.beam(radial(p,stem*1.087,a,z-depth),radial(p,stem*1.087,a+tau/16,z-depth),.172,.163,'wood')
        k.beam(radial(p,r-.19,a,z-.582),radial(p,r-.19,a+tau/16,z-.582),.108,.077,'bronze')
        if any(abs((a-opening+pi)%tau-pi)<width+.198 for opening,width in openings):continue
        if (j+round(p[0]))%3==0:
            x,y,h=radial(p,r-.134,a,z-.539)
            pendant(k,station(x,y),h,1.079,.213)
        if (j+round(p[1]))%5==0:
            vines(detail,p,a,r,z+.19,3176+int(r*116)+j,2.327)
    k.finish()
    detail.finish(0,True)


def ring_lights(s,p,z):
    k=Kit(s,'高悬环灯、曲梁、肋间花结')
    for j,t in enumerate(loop(4)):
        x,y,_=radial(p,5.105,t,z)
        # The lamp stays above the 1.9 m walk envelope.
        height=z+3.672
        for a in loop(3):
            k.rod(radial((x,y),.638,a,height),radial((x,y),.256,a,z+5.181),.023,'bronze',6)
        for n,a in enumerate(loop(24)):
            for v in [-.047,.041]:
                k.rod(radial((x,y),.683,a,height+v),radial((x,y),.683,a+pi/12,height+v),.026,'gilt',6)
            if n%3==0:
                X,Y,_=radial((x,y),.687,a,height)
                k.rod((X,Y,height-.08),(X,Y,height+.162),.046,'bronze',7)
                k.rod((X,Y,height+.074),(X,Y,height+.219),.056,'amber',7,.021)
        s.lamp('灯环暖光',(x,y,height+.086),79,'ffd28b',1.167)
    for i,a in enumerate(loop(16)):
        # Cantilevered curved members continue down the living trunk behind the inner bench.
        for sign in [-1,1]:
            line=[]
            for j in range(13):
                f=j/12
                line.append(radial(p,2.509+4.935*f**2.026,a+sign*.118*f,z+.42+4.395*(2*f-f*f)))
            k.strip(line,.141,.179,'wood')
            k.strip([(x,y,h-.137) for x,y,h in line],.05,.063,'bronze')
        for j in range(6):
            t=a+(j+.5)*pi/48
            k.rod(radial(p,2.96,t,z+.031),radial(p,3.272,t,z+.428),.059,'cedar',6)
    k.finish(.004)


def windows(s,p,z,r,h,doors,closed):
    """Small foils follow each arched light. The door below each lintel remains open."""
    k=Kit(s,'枝叶窗楣与小门挂灯')
    for i,a in enumerate(loop(8)):
        y1=a+pi*.5
        x,y,_=radial(p,r,a,z)
        at=station(x,y,y1)
        length=2*r*sin(pi/8)/cos(pi/8)
        if i in doors:
            w=1.088 if closed else 1.57
            for d in [-1,1]:
                u=d*(w+.269)
                k.beam(at(u,-.084,z+2.742),at(u,-.698,z+2.742),.082,.117,'wood')
                k.beam(at(u,-.038,z+2.401),at(u,-.488,z+2.742),.056,.057,'bronze')
                X,Y,_=at(u,-.626,z)
                pendant(k,station(X,Y),z+2.738,.594,.14)
            continue
        if closed:continue
        n=round(length/1.712)
        for j in range(n):
            u=length*((j+.5)/n-.5)
            for sign in [-1,1]:
                points=[]
                low=z+h-.92
                for index in range(12):
                    t=index*pi/6
                    x=.183*(cos(t)-1)*sign
                    height=.268*sin(t)-.236*abs(x)
                    points.append(at(u+x,.036,low+height))
                k.strip([*points,points[0]],.041,.042,'sandwood')
            k.rod(at(u,.052,z+1.116),at(u,.052,z+h-.581),.034,'bronze',6)
        for j in range(11):
            u=length*((j+.5)/11-.5)
            k.box(at(u,-.113,z+.316),(length/11-.014,.097,.371),'honey',y1)
    k.finish()


def bedspace(s,p,d,z):
    """Ornament and household objects attached to the actual bedside and reading window."""
    x,y=p
    k=Kit(s,'卧房 · 寝具和壁架')
    detail=Kit(s,'随手读本、插花与藤枝')
    u=x-2.294*d
    v=y-2.536
    # Two shelves on the rear partition, each with a pair of cleats and one line of objects.
    for j in range(2):
        h=z+1.588+j*.462
        k.box((u+d*.219,y-3.754,h),(1.842,.251,.079),'honey')
        for sign in (-1,1):
            k.beam((u+sign*.659+d*.227,y-3.809,h-.226),
                   (u+sign*.659+d*.227,y-3.647,h-.043),.063,.074,'cedar')
        for i in range(6):
            px=u+d*(.469-i*.153)
            py=y-3.746
            if (i+j)%3==1:
                crock(s,px,py,h+.044,.073,'lime' if j else 'bronze')
            else:
                for q in range(2):
                    height=.217+.044*cos(i*8.09+j*.644+q)
                    k.box((px+q*.058,py,h+.038+height/2),(.052,.153,height),
                          ['cedar','bookred','laurel','honey'][(q+i+j)%4])
                    k.box((px+q*.058,py+.077,h+.193),(.053,.011,.022),'bronze')
    y0=y-3.706
    cave=u+d*.869
    k.rod((cave,y0,z+2.059),(cave,y0,z+2.301),.139,'umber',9,.19)
    rng=Random(449+d)
    for j in range(18):
        t=j*2.3999
        end=(cave+.237*cos(t),y0+.119+.172*sin(t),z+rng.uniform(2.241,2.592))
        detail.rod((cave,y0,z+2.247),end,.015,'olive22',5)
        for g in range(3):detail_leaf(detail,end,t+g*1.917,.082,.147,.053,'fern')
    # Woven throw and fringed end keep the sheets visible, including the return view.
    for j in range(31):
        px=u+(j-15)*.043
        ht=z+.596+.016*cos(j*.761)
        k.box((px,v+.619,ht),(.046,.553,.031),'sage22')
        for offset in [-.217,.183,.219]:
            k.box((px,v+.619+offset,ht+.016),(.044,.025,.012),'ivory')
        k.rod((px,v+.889,ht),(px+.018*cos(j),v+1.141,z+.552),.01,'ivory',5)
    # A compact round stool, a book, a quill and an inkpot under the standing light.
    x1=x-d*4.315
    t=y+.134
    k.rod((x-d*3.719,t,z+.416),(x-d*3.719,t,z+.473),.231,'honey',12)
    for a in range(3):
        f=a*tau/3
        k.rod((x-d*3.719+.19*cos(f),t+.19*sin(f),z),
              (x-d*3.719+.149*cos(f),t+.149*sin(f),z+.418),.036,'cedar',7)
    for j in range(3):
        k.box((x1,y-.668,z+.843+j*.076),(.397,.328,.071),'bookred' if not j else 'olive22',.067*j)
        k.box((x1+d*.017,y-.668,z+.843+j*.076),(.397,.322,.045),'ivory',.067*j)
    k.rod((x1,y-.038,z+.794),(x1,y-.038,z+.916),.067,'bronze',8)
    k.rod((x1,y-.038,z+.885),(x1+.053,y+.114,z+1.203),.007,'honey',5)
    detail_leaf(detail,(x1+.038,y+.061,z+1.117),1.437,.178,.111,.036,'ivory')
    k.box((x1,y+.208,z+.796),(.498,.283,.008),'ivory',.127)
    k.box((x-d*.59,y-1.868,z+2.339),(.256,.145,.112),'honey')
    k.beam((x-d*.736,y-1.868,z+2.318),(x-d*1.222,y-1.868,z+2.318),.06,.068,'cedar')
    pendant(k,station(x-d*1.2,y-1.868),z+2.33,.363,.106)
    k.finish(.003)
    detail.finish(0,True)


def bridges(s,pt,n,w):
    k=Kit(s,'桥头木锚、缠绳和垂吊绳股')
    for d in [-1,1]:
        rho=d*(w*.5-.106)
        # Lashing reaches the bolt heads on the outboard faces of both end posts.
        for t in [0,1]:
            x,y,h=pt(t,1.084,rho)
            for j in range(5):
                k.rod((x,y,h-.19+j*.073),(x,y,h-.144+j*.073),.146,'hemp',10)
            k.rod((x,y,h+.272),(x,y,h+.517),.135,'bronze',9,.032)
        for j in range(n):
            a=j/n
            b=(j+1)/n
            if j%5==0:
                x,y,h=pt(a,1.091,rho)
                k.rod((x,y,h-.097),(x,y,h+.096),.074,'hemp',8)
            u=1.316-.209*sin(pi*a)
            v=1.316-.209*sin(pi*b)
            k.rod(pt(a,u,rho),pt(b,v,rho),.059,'hemp',8)
            if not j%2:k.rod(pt(a,u,rho),pt(a,.202,rho),.016,'hemp',5)
    k.finish()


def edge(s,elevation):
    """A distant thicket, a warm middle layer and real ferns around the entrance."""
    rng=Random(7894)
    r=rng.uniform
    s.group('林下 · 蕨类与堆叶')
    k=Kit(s,'树下蕨叶和草花')
    twigs=Kit(s,'蕨类羽叶与林径花序')
    def fern(x,y,w,q,flowers=False):
        z=elevation(x,y)-.043
        for j in range(q):
            a=j*2.39992+q
            b=Vector((x,y,z))
            d=Vector((cos(a),sin(a),0))*w*r(.69,1.283)
            v=Vector((0,0,w*r(.824,1.416)))
            top=b+v*.797+d*.449
            tip=b+v*.664+d
            col=rng.choice(['olive22','leaf','fern','fern'])
            k.rod(b,top,.016,col,4,.009)
            k.rod(top,tip,.009,col,4,.003)
            if flowers and not j%3:
                k.rod(top,(top.x+.045,top.y,top.z+.186),.045,'heather' if q%2 else 'ivory',6,.016)
            for g in range(5):
                pt=top.lerp(tip,g/5)
                for sign in [-1,1]:
                    detail_leaf(twigs,pt,a+sign*.846,(.039-g*.012)*w,.264*w*(1-.121*g),.087*w,col)
            detail_leaf(twigs,tip,a,-.057*w,.248*w,.059*w,col)
    for sign in [-1,1]:
        for j in range(96):
            x=sign*r(2.656,8.979);y=r(-35.67,-12.88)
            fern(x,y,r(.138,.963),rng.randint(4,9),j%3==0)
        for j in range(68):
            fern(sign*r(3.526,10.831),r(.225,20.71),r(.396,1.372),rng.randint(4,9))
        for j in range(64):
            f=r(0,pi*2)
            p=radial((20*sign,-5),r(2.671,7.098),f,0)
            fern(p[0],p[1],r(.244,1.006),rng.randint(5,8))
        for j in range(18):
            p=radial((0,15),r(3.121,6.231),r(-pi,pi),0)
            fern(p[0],p[1],r(.217,1.232),rng.randint(5,7))
        for j in range(94):
            x=sign*r(2.173,3.949);y=r(-37.53,-13.448)
            t=r(.059,.216)
            k.rod((x,y,-.222),(x,y,t-.087),t*1.311,'moss' if j%4 else 'rock',6,t*.734)
    for j in range(2165):
        x=r(-2.221,2.231);y=r(-37.562,-12.114)
        if abs(x)<1.69 and j%3:continue
        detail_leaf(twigs,(x,y,.0063),j*2.397,.006,r(.084,.196),r(.036,.082),rng.choice(['autumn','honey','sunleaf']))
    k.finish()
    twigs.finish(0,True)
    s.group('中景 · 低枝和林间灌丛')
    k=Kit(s,'低枝与小树群')
    detail=Kit(s,'透光叶片与弯枝')
    for j in range(191):
        a=j*2.399933
        radius=r(38,61)
        x=radius*cos(a);y=9+radius*sin(a)
        if abs(x)<5 and y<0:continue
        if x<0 and y<-17 and abs(x-.642*y)<9.63:continue
        z=elevation(x,y)-.416
        height=r(3.217,11.819)
        foot=Vector((x,y,z))
        tip=Vector((x+r(-1.3,1.3),y+r(-1.3,1.3),z+height))
        k.rod(foot,tip,.117,'rind',7,.049)
        for f in range(6):
            b=f*2.39959+a
            origin=foot.lerp(tip,.193+.12*f)
            mid=origin+Vector((cos(b)*1.18,sin(b)*1.18,.14*height))
            side=origin+Vector((cos(b)*2.261,sin(b)*2.261,.196*height))
            k.rod(origin,mid,.059,'greybark',6,.036)
            k.rod(mid,side,.039,'rind',5,.013)
            tone=rng.choice(['leaf','sunleaf','autumn','forest','leaf','fern','olive22'])
            for q in range(7):
                d=b+q*2.39978
                pt=side+Vector((cos(d)*r(.166,1.418),sin(d)*r(.166,1.472),r(-.437,.61)))
                detail.rod(side,pt,.026,'rind',4,.009)
                for jj in range(11):
                    u=d+jj*2.39996
                    pos=pt+Vector((cos(u)*r(.04,.39),sin(u)*r(.04,.44),r(-.389,.372)))
                    detail_leaf(detail,pos,u,r(-.271,.453),r(.157,.788),r(.082,.259),tone if jj%4 else 'sunleaf')
    k.finish()
    detail.finish(0,True)


def weather(s):
    """Living bark, moss and warm leaf transmission in one physically continuous canopy."""
    import bpy
    for mat in tuple(bpy.data.materials):
        key=mat.get('类别')
        if not key or not mat.node_tree:continue
        g=Graph(mat.node_tree)
        # Depth falloff starts beyond the loaded platforms. Keep the five support trunks legible.
        for node in mat.node_tree.nodes:
            if node.label in ('谷中薄雾','天光散射'):
                node.inputs['From Min'].default_value=49.
                node.inputs['From Max'].default_value=139.
                node.inputs['To Max'].default_value=.433 if node.label=='谷中薄雾' else .085
        tree=key in ('rind','bark','greybark')
        leaf=key in ('fern','sunleaf','autumn','leaf','forest','olive22','lichen','greyfern','moss','heather')
        timber=key in ('burl','cedar','honey','wood','hemp','sandwood')
        if not (tree or leaf or timber):continue
        b=next((node for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED'),None)
        if not b or not b.inputs['Base Color'].is_linked:continue
        c=b.inputs['Base Color'].links[0].from_socket
        pos=g.node('NewGeometry',-1244,1962,'无接缝世界坐标').outputs['Position']
        distance=g.node('CameraData',-451,1767,'林下空气').outputs['View Distance']
        if tree:
            flecks=g.noise(pos,(1.19,1.198,.145),4.878,-741,2161,'纵向裂隙')
            m=g.linear(.293,.631,.939,.013,flecks,-183,1938,'脊皮暗部')
            c=g.tint(c,'483728',m,106,2066,'深色树皮')
            fungus=g.noise(pos,(.92,.762,.644),2.172,-731,2852,'苔痕')
            t=g.linear(.528,.694,0,.873,fungus,-115,2869,'附生斑痕')
            c=g.tint(c,'717843',t,387,2369,'苔藓','MIX')
            ridges=g.node('Bump',1128,2318,'深槽')
            ridges.inputs['Distance'].default_value=.05
            ridges.inputs['Strength'].default_value=.586
            g.link(flecks,ridges.inputs['Height'])
            if b.inputs['Normal'].is_linked:g.link(b.inputs['Normal'].links[0].from_socket,ridges.inputs['Normal'])
            g.link(ridges.outputs['Normal'],b.inputs['Normal'])
        if tree or leaf:
            mist=g.linear(32.7,119.4,0,.319,distance,-142,1668,'向阳林雾')
            c=g.tint(c,'a9a789',mist,646,1582,'透气度','MIX')
            if leaf:
                b.inputs['Emission Color'].default_value=(*rgb('facc65' if key in ['sunleaf','autumn'] else 'c3bf76'),1)
                illum=g.linear(12,108,.067,.313,distance,295,1382,'林隙透光')
            else:
                b.inputs['Emission Color'].default_value=(*rgb('ccbca8'),1)
                illum=g.linear(43.8,121,0,.256,distance,295,1382,'穿林薄雾')
            g.link(illum,b.inputs['Emission Strength'])
        if timber:
            n=g.noise(pos,(.788,.8,1.118),2.267,-398,2118,'旧漆磨损')
            t=g.linear(.226,.688,.413,.042,n,74,2137,'光泽变浅')
            c=g.tint(c,'998263',t,435,2018,'陈木')
        g.link(c,b.inputs['Base Color'])
        b.location=(1878,458)
        next(o for o in mat.node_tree.nodes if o.type=='OUTPUT_MATERIAL').location=(2181,418)
