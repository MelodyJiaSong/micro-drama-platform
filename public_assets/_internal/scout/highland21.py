"""双瀑栖谷 · 外层流域、东南入谷小径与近岸地衣。"""
from math import sin,cos,pi,tau,exp
from random import Random
from mathutils import Vector
from mathutils.noise import noise
from blocks import sides,loop
from settlement import Kit
from surfaces import Graph


def fold(x,y,z):
    return noise(Vector((x,y,z)),noise_basis='PERLIN_ORIGINAL')


def ridge(s,x,y,w,d,z,high):
    # The forest's original random stream also drives the architecture. Keep those anchors invariant.
    for _ in range(4*43*5*12):s.r(0,1)
    rand=Random(7463)
    trees=Kit(s,'林脊 · 冷杉与桦林')
    for j in range(4):
        pts=[];faces=[]
        m=392
        for k in range(36):
            f=k/35
            for i in range(m):
                a=i*tau/m
                c=cos(a);b=sin(a)
                south=exp(-((c-.052)/(.49+.053*j))**2)*max(0,-b)
                east=exp(-((b+.07)/.46)**2)*abs(c)
                # The south pass is visible down the main axis from the round court.
                q=fold(4.661*c,4.661*b+.834*f,j+.319)
                t=fold(13.519*c,13.519*b+1.113*f,4.378*f+1.35*j)
                g=fold(31*c+3.9*f,31*b+j,8.617*f+j)
                r=1.056+.324*j+.481*f+.076*q+.045*t+.019*g+.229*south+.121*east
                t0=.767+.061*fold(c*5,b*5,j+2.751)
                peak=high*(.579+.361*j+.161*sin(4*a+j+.3)+.213*cos(6*a-1.265*j)+.189*q+.071*t)
                peak*=1.-(.807-.089*j)*south-.491*east
                reach=(min(1.,f/t0)**.819-.512*max(0,f-t0)/(1-t0))
                h=z-2.133+peak*reach+(.887+f*.23)*(4.356*q+1.716*t+1.031*g)
                X=x+w*r*c+.641*g;Y=y+d*r*b+.641*q
                pts.append((X,Y,h))
                if k:
                    u=(k-1)*m+i
                    e=(k-1)*m+(i+1)%m
                    faces.append((u,u+m,e+m,e))
                if not j and 3<k<22 and (Y<-52 or abs(X)>69):
                    if rand.random()>.69 or q+.6*t<-.067:continue
                    pine(trees,X,Y,h,rand.uniform(4.21,9.281),rand,i%9==0)
        s.mesh('远涧 · 第%d层山脊'%(j+1),pts,faces,['ashlar','ash','rock','slate'][j],smooth=True)
    trees.finish(0,True)


def pine(k,x,y,z,h,rng,warm=False,detailed=False):
    # Tapered boughs have shorter reach at the windward edge.
    u=rng.uniform
    lean=u(-.037,.044)
    k.rod((x,y,z-2.45),(x+h*lean,y,z+h*.824),.033*h,'bark',6,.009*h)
    m=rng.choice(['copperleaf','autumn','leaf']) if warm else rng.choice(['leaf','fir21','spruce21'])
    if detailed:
        # A tight core keeps the canopy opaque in medium shots.
        for level in [.207,.438,.667]:
            k.rod((x+lean*h*level,y,z+h*level),(x+lean*h*(level+.318),y,z+h*(level+.318)),
                  h*(.176-.162*level),m,8,.012*h)
        branch=Random(round((x+759)*267.44+y*86.19))
        for j in range(39):
            level=j/38
            base=h*(.147+.821*level)
            a=j*2.3971+branch.uniform(-.205,.205)
            d=h*(1.094-.946*level)*branch.uniform(.143,.302)
            q=base-h*branch.uniform(.013,.087)*(1.351-level)
            up=(.104+.052*branch.random())*h*(1-.52*level)
            w=d*branch.uniform(.417,.741)
            dx,dy=cos(a),sin(a)
            pts=[]
            for i in (0,.51,1):
                r=d*i
                for z0,delta in [(-up*.264,-w*.382),(-up*.273,w*.382),(0,w),(up,0.),(.008,-w)]:
                    pos=base*(1-i)+q*i+z0*(1.-i**2.43*.968)
                    widen=delta*(1.046-i**1.621)*branch.uniform(.68,1.168)
                    pts.append((x+pos*lean+dx*r-dy*widen,y+dy*r+dx*widen,z+pos))
            k.poly(m if j%5 else ('autumn' if warm else 'spruce21'),pts,sides(5,3))
        return
    for j in range(3):
        ht=h*(.151+.244*j)
        top=ht+h*(.568-j*.096)
        points=[]
        for q in (0,.314,1):
            for a in loop(7):
                w=h*u(.155,.269)*(1.052-.291*j)*(1.051-q)
                H=ht+q*(top-ht)+h*u(-.088,.069)
                points.append((x+cos(a)*w+H*lean,y+sin(a)*w,z+H))
        k.poly(m,points,sides(7,3))


def valley(s):
    """A secondary stream, serpentine approach and woody hillside continue beyond the bridge set."""
    s.group('南道 · 远涧和林场')
    trees=Kit(s,'远涧林木')
    shrubs=Kit(s,'谷道林边 · 草丛')
    road=Kit(s,'石径边缘')
    rng=Random(2978)
    ru=rng.uniform
    def roll(x,y):
        f=max(0,min(1.,(-y-62.89)/18))
        return 2.478+f*(.32+1.79*fold(.061*x,.028*y,.285)+.219*cos(y*.171)+
                         .114*max(0,abs(x)-8.5)*(1.128+.61*cos(.071*y+x*.08)))
    s.ground('林道外延',[-84,-122,87,-61],roll,'turf',122,77)
    course=[(2.172,-63.739,3.722),(-3.21,-72.82,3.361),(-3.713,-80.481,3.117),
            (-1.906,-84.114,2.813),(8.1,-90.872,2.511),(18.632,-95.832,2.363)]
    s.slab('谷道延长',course,5.312,1.612,'road')
    for side in [-1,1]:
        for j in range(91):
            x=side*ru(7.01,56.427)
            y=ru(-100,-61.811)
            if x>-7 and x<21 and y<-80:continue
            pine(trees,x,y,roll(x,y)-.457,ru(4.118,13.91),rng,j%3==1,True)
        # Release the exposed edges of the front lawn into non-periodic clusters of saplings.
        for j in range(159):
            x=side*ru(7.6,54.23);y=ru(-63,-25.67)
            if x>0 and x<11.11 and -62<y<-38:continue
            if x<0 and abs(x-.493*(y-10))<6.53:continue
            z=2.958+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
            if j%5==3:
                pine(trees,x,y,z-.376,ru(3.63,9.138),rng,j%3==1,True)
            for t in range(5):
                a=2.398*t
                d=ru(.21,1.19)
                vx=x+d*cos(a);vy=y+d*sin(a)
                shrubs.rod((vx,vy,z-.55),(vx+.16,vy+.166,z+ru(.42,1.561)),ru(.216,.421),
                           rng.choice(['leaf','turf','reed','spruce21','copperleaf']),7,.042)
        for j in range(17):
            y=-26.081-j*2.184
            centre=5.857*max(0,min(1,(-y-40.239)/7.523))*max(0,min(1,(y+70.77)/14.863))
            x=centre+side*(3.881+.538*cos(j*.846))
            if j%6==4:continue
            road.box((x,y,3.103),(.745,1.883,ru(.611,.998)),'wet',side*.057)
            road.box((x,y,3.652),(.796,2.041,.176),'limestone',side*.057)
            if j%3==0:
                road.box((x,y,3.587),(.609,.609,1.564),'ashlar')
                road.box((x,y,4.413),(.821,.821,.241),'slab')
                road.rod((x,y,4.533),(x,y,5.016),.194,'amber',8)
                road.rod((x,y,5.041),(x,y,5.294),.371,'bronze',8,.054)
    # A low broken band of trees clips the raw foot of the rock face in the bridge profile.
    for side in [-1,1]:
        for j in range(58):
            x=side*ru(53.1,78.05)
            y=ru(-2.871,29.72)
            # Talus carries the trees. Leave the full channel open under the arch.
            z=1.132+max(0,y+1.019)*.267+.641*fold(x*.219,y*.107,.51)
            s.rock('林下溪岸',(x,y,(z-1.2)/2),(ru(2.55,4.52),ru(2.146,3.813),1.797+z*.472),'wet',9,.198)
            pine(trees,x,y,z-.602,ru(4.617,11.337),rng,j%3==0,True)
        for j in range(32):
            x=side*ru(49.,71.)
            y=ru(-5.672,-.329)
            s.rock('林下溪岸',(x,y,-.211),(ru(.461,2.07),ru(.484,2.416),ru(.574,2.337)),'wet',8,.24)
    trees.finish()
    shrubs.finish(0,True)
    road.finish(.028)


def cliff_light(s):
    import bpy
    from palette import rgb
    for m in tuple(bpy.data.materials):
        key=m.get('类别')
        if not m.node_tree or key not in {'ashlar','rock','ash','wet','slate','turf','spruce21','fir21'}:continue
        g=Graph(m.node_tree)
        bsdf=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bsdf or not bsdf.inputs['Base Color'].is_linked:continue
        c=bsdf.inputs['Base Color'].links[0].from_socket
        geo=g.node('NewGeometry',-846,2473,'远崖石纹').outputs['Position']
        distance=g.node('CameraData',1141,-334,'谷地深度').outputs['View Distance']
        if key in {'ashlar','rock','ash','slate','wet'}:
            n=g.noise(geo,(.237,.219,.531),.546,98,2561,'裂隙植被')
            f=g.linear(.468,.674,.048,.68,n,477,2448,'暗部')
            c=g.tint(c,'484636',f,928,2413,'林间落影')
            n=g.noise(geo,(.591,1.213,.781),1.092,118,2901,'细苔')
            f=g.linear(.551,.691,0,.263,n,497,2935,'向阴')
            c=g.tint(c,'78744e',f,1372,2417,'杜鹃丛','MIX')
        f=g.linear(47.8,163,0,.652,distance,1487,-397,'山腰雾线')
        c=g.tint(c,'83a0a5',f,1618,922,'谷口烟岚','MIX')
        bsdf.location=(2051,186)
        next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL').location=(2439,176)
        g.link(c,bsdf.inputs['Base Color'])
        if key!='turf':
            bsdf.inputs['Emission Color'].default_value=(*rgb('b4c6ca'),1)
            t=g.linear(59.53,155.,0,.372,distance,1567,-628,'远处空气')
            g.link(t,bsdf.inputs['Emission Strength'])
