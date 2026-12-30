"""岛南的石隙。左侧背岩、右侧低崖和远山按可走点的两边反求，另核界外通行。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from littoral import *
from bronzework import sweep
from mathutils import noise,Matrix
from math import pi
from stonefinish import rgb

def facing(s,m):
    def aim(name,eye,target,lens):
        if not s.objects.get(name):return
        camera(s,m,name,eye,target,lens)
    aim('path_front',(-33.848,-163.104,1.627),(-33.494,-154.013,1.267),30.71)
    aim('path_reverse',(-33.142,-152.581,1.646),(-33.602,-161.112,1.102),28.51)
    aim('path_side',(-32.186,-160.642,1.371),(-33.965,-156.941,1.057),27.561)
    aim('path_wide',(-33.891,-165.246,2.174),(-33.147,-154.731,1.146),22.64)
    camera(s,m,'path_plan',(-33.597,-157.93,29.712),(-33.597,-157.93,0),32,12.434)
def make_foliage(index,tone,haze=False):
    m=finish('密林 · '+str(index),tone,2.16,226,.00089,(.42,.69),(1.54,1.13,1.01))
    t=m.node_tree;n=t.nodes;l=t.links
    out=next(k for k in n if k.type=='OUTPUT_MATERIAL')
    prev=out.inputs[0].links[0].from_socket
    trans=n.new('ShaderNodeBsdfTranslucent');trans.inputs[0].default_value=rgb(tone[2]);trans.location=(435,128)
    blend=n.new('ShaderNodeMixShader');blend.location=(671,330);blend.inputs[0].default_value=.295
    l.new(prev,blend.inputs[1]);l.new(trans.outputs[0],blend.inputs[2])
    l.new(blend.outputs[0],out.inputs[0]);out.location=(863,331)
    if haze:air(m,19.4,80.3)
    return m
def air(mat,start,stop,power=.62):
    # 仅远岫及背光林冠的随距空气色。保留实体山体、自影和岸坡遮挡。
    if mat.get('空气色'):return
    tree=mat.node_tree;L=tree.links;n=tree.nodes
    out=next(o for o in n if o.type=='OUTPUT_MATERIAL')
    src=out.inputs[0].links[0].from_socket
    cam=n.new('ShaderNodeCameraData');cam.location=(409,-365)
    mix=n.new('ShaderNodeMixShader');mix.location=(931,203)
    fall=n.new('ShaderNodeMapRange');fall.interpolation_type='SMOOTHERSTEP';fall.location=(638,-318)
    for j,v in enumerate([start,stop,.0,power],1):fall.inputs[j].default_value=v
    colour=n.new('ShaderNodeEmission');colour.inputs[0].default_value=(.342,.458,.518,1)
    colour.inputs[1].default_value=.824;colour.location=(581,-61)
    L.new(cam.outputs[2],fall.inputs[0]);L.new(fall.outputs[0],mix.inputs[0])
    L.new(src,mix.inputs[1]);L.new(colour.outputs[0],mix.inputs[2])
    L.new(mix.outputs[0],out.inputs[0]);out.location=(1151,258)
    mat['空气色']=(start,stop,power)
def granite(s,art):
    col=getcol(s,'island.ravine')
    remove([o for o in s.objects if o.get('part') in ('island.ravine','island.lowland') and not o.name.startswith(('坳底','花径与落英'))])
    for o in objects(s,'island.ravine'):put(o,art['sand'])
    faces=Work(col,'island.ravine')
    r=random.Random(588);random.seed(417);u=r.uniform
    walk=records('cliff');y0=place(16,117,94).y;y1=place(16,117,2).y
    def edge(y,side):
        cells=[place(16,x,h).x for x,h in walk if abs(place(16,x,h).y-y)<2.31]
        a=max(cells) if side==1 else min(cells)
        return a+side*(.473+.084*sin(y*2.79)+.061*cos(y*.853)+.239*(1+cos(y*.486+side*1.345)))
    n=522
    ys=[y0+(y1-y0)*i/n for i in range(n+1)]
    raw={a:np.array([edge(y,a)for y in ys])for a in (-1,1)}
    def sample(y,a):return float(np.interp(y,ys,raw[a]))
    # 裂隙退在实机边界以外，防止侵入转身余量。以不同的倾斜和风化带相叠。
    g=Earth(None);herbs=[];stones=[]
    for side in [-1,1]:
        pts=[];f=[];k=31
        for i,y in enumerate(ys):
            x=raw[side][i]
            top=3.92+1.251*sin(.33*y)+.419*sin(1.321*y)+.421*cos(.87*y)
            for j in range(k+1):
                t=j/k
                p=noise.fractal(V((y*.494,t*7.21,side*2.41)),.771,2.121,5)
                if side<0:
                    dx=.13+.445*t+.276*sin(t*8+y*.27)+.141*p
                    z=-.442+top*t+.091*p
                else:
                    dx=1.32*t+.183*p
                    z=-.32+.273*sin(t*pi)+.063*p-.741*t**2+.031*cos(y*4.321)
                q=len(pts);pts.append((x+side*max(.04,dx),y,z))
                if i and j:
                    h=q-k-2
                    f.append((h,q-1,q,h+1))
        faces.mesh('峡谷壁与林木'if side<0 else'峡谷壁与林木 · 临溪侧',pts,f,art['rock'][side+1],True)
    # 分层的片岩、溪谷侧低石，沿脚下石缝种错开的蕨与茎。
    for i in range(417):
        y=u(y0+.56,y1-.57)
        x=sample(y,-1)
        z=u(.036,3.61);rx=u(.28,.926);ry=u(.321,.885);rz=u(.29,1.247)
        anchor=min(sample(y+t*ry,-1)for t in (-1,0,1))
        g.rock(r.choice(art['rock']),(anchor-1.238*rx-.086,y,z),(rx,ry,rz),19,11,.246)
        if i%4==0:
            y=u(y0+.5,y1-.5);xx=sample(y,1);rx=u(.13,.612);h=u(.156,.629)*(.864+.232*sin(y*.671))
            g.rock(r.choice(art['rock']),(xx+rx*1.19+.074,y,-.085),(rx,u(.141,.641),h),17,9,.265)
    for i in range(8521):
        y=u(y0,y1);a=r.choice([-1,1]);x=sample(y,a)
        if i%2:
            z=u(-.42,.513)
            herbs.append((x+a*z,y,-.019,u(.064,.351)*(.867+.236*cos(y*3.1))))
        else:
            # 山口细砾嵌在路表，粗粒在边沟。
            dx=u(-.421,.328) if i%3 else -u(.165,1.784)
            rr=u(.013,.071) if dx>-.271 else u(.006,.03)
            g.rock(r.choice(art['rock']),(x+a*dx,y,-.024),(rr,rr*u(.54,1.19),rr*u(.149,.382)),6,4,.28)
    for i in range(3700):
        y=u(y0,y1);x=sample(y,r.choice([-1,1]))
        herbs.append((x+u(-.283,.247),y,-.012,u(.048,.202)))
    for h in unpack(g,col,'island.ravine','溪石与岩层'):
        h['坡面']=True
    crevice(col,'island.ravine',art['grass'],herbs,9401)
    return col,ys,sample

def wood(s,col,ys,gap,art):
    r=random.Random(2592);u=r.uniform
    pigments=[make_foliage(i,t,True) for i,t in enumerate([
        ['111913','263C22','586A42','79804C'],['151714','293926','415333','627943'],
        ['12170D','334424','63703B','969848'],['122021','30442B','456038','7E9454'],
        ['172019','414C24','667436','8F9F57']])]
    wood=finish('峡谷 · 青栲',['141811','2F3026','4B493B','646045'],2.79,217,.0037,(.481,.762),(3.41,3.312,.47),moss='39482C')
    # 带节枝条和真实叶尖。方向与主脉相关，茎上交替，避免整排相同轮廓的冠。
    W=Work(col,'island.ravine')
    for side,count in [(-1,19),(1,8)]:
        for n in range(count):
            y=ys[0]+(n+u(.18,.81))*(ys[-1]-ys[0])/count
            x=gap(y,side)
            if side==1 and -167.332<y<-149.2:continue
            root=V((x+side*u(.7,1.276),y,-.094));height=u(3.31,6.47);radius=u(.078,.166)
            pts=sweep([root,root+V((.091,-.084,height*.262)),root+V((side*.193,.068,height*.553)),root+V((u(-.45,.38),-.27,height*.832)),root+V((u(-.47,.45),.51,height))],6)
            W.tube('山坳紫檀干',pts,[radius*(1.188-.975*i/(len(pts)-1)+.526*exp(-i*.717))for i in range(len(pts))],wood,14)
            leaves=[];faces=[];colors=[]
            for i in range(9):
                b=pts[r.randint(13,23)]
                a=u(0,tau)
                d=u(.865,2.337)
                tip=b+V((d*cos(a),d*sin(a),u(.152,1.131)))
                if tip.z<2.467:tip.z=2.467
                axis=sweep([b,b.lerp(tip,.46)+V((.067,.11,.181)),tip],4)
                W.tube('林隙细枝',axis,[radius*(.307-.248*t/(len(axis)-1))for t in range(len(axis))],wood,8)
                for k in range(13):
                    v=axis[r.randint(3,len(axis)-1)]
                    phase=a+u(-2.012,2.012);dx=V((cos(phase),sin(phase),u(-.552,.475)))*u(.35,1.116)
                    for h in range(24):
                        o=v+dx*u(.126,1.156)+V((u(-.123,.102),u(-.09,.073),u(-.081,.056)))
                        q=phase+(-1 if h%2 else 1)*u(.359,1.415)
                        span=u(.087,.197)
                        e=V((cos(q),sin(q),u(-.614,.272)))*span
                        l=V((-sin(q),cos(q),u(-.462,.45)))*span*u(.135,.298)
                        mid=o+e*.467+V((0,0,u(.005,.026)))
                        j=len(leaves)
                        leaves.extend([o,mid+l,mid+V((0,0,.0039)),mid-l,o+e])
                        faces.extend([(j,j+1,j+2),(j+1,j+4,j+2),(j+4,j+3,j+2),(j+3,j,j+2)])
                        colors.extend([r.randrange(len(pigments))]*4)
            detail(col,'island.ravine','叶片 · 栲与小青竹',pigments,leaves,faces,colors)
    # 石缝中的真正卷曲羽片。
    for layer in range(3):
        vs=[];fs=[];colours=[]
        for k in range(130):
            y=u(ys[0]+.6,ys[-1]-.5);side=1 if k%3==0 else -1
            x=gap(y,side)+u(-.09,.137)
            origin=V((x,y,-.024))
            for shoot in range(6):
                alpha=tau*shoot/6+u(-.22,.29)
                ex=V((cos(alpha),sin(alpha),0));ey=V((-ex.y,ex.x,0))
                reach=u(.143,.467);lift=u(.162,.493)
                def arc(t):return origin+ex*reach*(t**1.3)+V((0,0,lift*(1.314*t-.872*t*t)))
                last=None
                for step in range(15):
                    t=step/14;pt=arc(t);w=.0032*(1-.78*t)
                    j=len(vs);vs.extend([pt-ey*w,pt+ey*w])
                    if last is not None:fs.append((last,j,j+1,last+1));colours.append(1)
                    last=j
                    if step<3:continue
                    for side0 in (-1,1):
                        length=(.064*sin(t*2.845)+.013)*u(.66,1.23)
                        e=(ey*side0*.71+ex*.478)*length+V((0,0,.022*(1-t)))
                        mid=pt+e*.451+V((0,0,.0042))
                        j=len(vs);vs.extend([pt,mid-ex*.0096,pt+e,mid+ex*.0082])
                        fs.append((j,j+1,j+2,j+3));colours.append(r.randrange(len(pigments)))
        detail(col,'island.ravine','蕨叶 · 湿崖',pigments,vs,fs,colours)
    for eye,target,size,power,color in [
        ((-31.764,-154.571,5.22),(-33.744,-158.387,0),(5.341,6.341),1329,(1,.938,.801)),
        ((-30.08,-163.617,6.276),(-33.08,-161.17,.627),(6.22,5.846),984,(.827,.93,1)),
        ((-31.654,-145.4,7.333),(-34.48,-149.14,1.241),(4.357,8.16),1863,(1,.951,.81))]:
        area(s,col,'林隙 · 移动天光',eye,target,size,power,color)
    for o in s.objects:
        if o.name.startswith('林隙 · 移动天光'):o['part']='lights.path'

def ridges(s,art):
    # 移除上一版在岩坡上悬浮的整球树冠。保留岛的截面与坐标，重新从山面长出斑驳的纹理。
    remove(objects(s,'outside.back'))
    layers=[finish('积翠 · 岩山'+str(i),t,.284,17.17,.134,(.74,.88),(1.15,1.17,1.736),moss='35432A')for i,t in enumerate([
        ['101B18','203B2D','3C523B','566143'],['141E19','233932','4A533B','595E41'],['19221E','2C4438','495835','74704D']])]
    for i,mat in enumerate(layers):air(mat,11.4,99.6+i*8,.936)
    col=getcol(s,'outside.mount')
    for i,o in enumerate(objects(s,'outside.mount')):
        put(o,layers[i%3])
        if o.type=='MESH':
            for poly in o.data.polygons:poly.use_smooth=True
    W=Work(col,'outside.mount')
    for i,(x,y,rx,ry,ht) in enumerate([(-6.23,-170.,18.4,43.1,9.44),(-10.,-236.,11.49,29.8,5.48),(-18.2,-280.,35.4,22.2,9.1),(-57.,-298.,29.1,13.32,7.1),(-25.,-314.,66.7,18.2,11.84)]):
        pts=[];fs=[];n=151;h=172
        for j in range(h+1):
            v=2*j/h-1
            for k in range(n+1):
                u=2*k/n-1;a=x+rx*u;b=y+ry*v
                q=noise.ridged_multi_fractal(V((a*.074,b*.098,2.61+i)),.731,2.157,7.3,1.08,1.68)
                t=noise.fractal(V((a*.245,b*.183,.733)),.82,2.12,5)
                r=max(0,1-u*u-v*v+.12*sin(a*.69+b*.12)+.087*t)*min(1,(1-abs(u))*6,(1-abs(v))*7.61)
                z=-1.44+ht*r**1.242*(.486+.273*q+.11*t)
                pts.append((a,b,z));p=len(pts)-1
                if k and j:fs.append((p-n-2,p-n-1,p,p-1))
        W.mesh('海雾后山 · 层峰',pts,fs,layers[i%3],True)
    for o in objects(s,'outside.ocean'):
        if not o.name.startswith('外海及莲湖'):continue
        a=o.active_material.copy();put(o,a)
        for q in a.node_tree.nodes:
            if q.type=='BUMP':
                q.inputs['Distance'].default_value=.0175
                q.inputs['Strength'].default_value=.5
            if q.type=='BSDF_PRINCIPLED':q.inputs['Roughness'].default_value=.149
        air(a,33,129,.618)
def change(s,m):
    art=mats()
    c,ys,f=granite(s,art)
    print('新坡面',len(ys),flush=True)
    wood(s,c,ys,f,art)
    facing(s,m);ridges(s,art)
    m['山坳实测边线']=[[round(y,4),round(f(y,-1),4),round(f(y,1),4)]for y in ys]
    bpy.context.view_layer.update()
    print('谷侧透空',len(ys),min(b-a for y,a,b in m['山坳实测边线']),flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        change(s,m)
        persist(folder,k,s,m)
