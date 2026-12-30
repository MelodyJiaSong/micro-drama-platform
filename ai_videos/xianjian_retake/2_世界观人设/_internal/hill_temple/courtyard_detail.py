"""井前石子、近墙草、砖面灰尘、树冠和迎风山墙。只用于庙所在的母工程。"""
from timber import *
from grove import vec,scatter,make_pine,make_broad,THICK
from finish import simple,linear
def stone_walk():
    terrain=surface('temple')
    stones,done=batch(COURT+'/井下石路',0,'litter',smooth=True)
    r=random.Random(391701)
    # 原版 S8 门前曲线与绕井的碎石。石顶不高于相邻路面 2.2 厘米。
    pts=0
    for row in range(141):
        y0=row*.117-7.3
        for j in range(326):
            x=-17.51+j*.127+(.056 if row%2 else 0)+r.uniform(-.021,.021)
            y=y0+r.uniform(-.021,.021)
            well=math.hypot(x+13.945,y-5.58)
            if (abs(x)<6.53 and y>-.94)or well<.824:continue
            w=terrain.sample(x,y,'w')
            if w<.29 and well>2.17:continue
            if terrain.sample(x,y,'d')>-.043:continue
            z=terrain.sample(x,y)
            cut=clip(.319+.171*sin(y*2.8-1.3*x)+.081*sin(x*3.673)) if x<-6.04 or x>5.22 else .136
            chance=(.18*cut+.91*cut*w**2) if well>2.13 else .734-.196*(well-1.02)
            if r.random()>chance:continue
            dx=(terrain.sample(x+.051,y)-terrain.sample(x-.051,y))/.102
            dy=(terrain.sample(x,y+.051)-terrain.sample(x,y-.051))/.102
            if abs(dx)+abs(dy)>.367:continue
            spin=Euler((atan2(dy,1),-atan2(dx,1),0)).to_matrix()@Matrix.Rotation(r.random()*tau,3,'Z')
            w=r.uniform(.036,.078);h=r.uniform(.014,.033)
            mat=r.choices(['碎砾','崖石','旧页岩','片岩','泥石'],[.17,.24,.19,.21,.19])[0]
            stones(mat).ball((x,y,z-.61*h),(w,w*r.uniform(.58,.939),h),spin,7,3,.196)
            pts+=1
    done('井前露石')
    stamp('井前石路',pts)
def brush():
    r=random.Random(15232);f=surface('temple')
    branch,finish=batch(COURT+'/崖缘林下',1,'soft',smooth=True)
    n=0
    for cx,cy,a,b,num in [(0,15.,13.62,4.6,1637),(-9.1,5.6,3.,8.8,384),(10,6.7,4.36,6.52,438),
                          (-11.7,-11.8,8.472,3.4,450),(4.13,-13.471,14.18,4.073,1726),
                          (15.29,-6.99,5.108,4.044,829),(20.415,7.473,6.34,4.213,772),
                          (1.45,-4.5,14.35,6.211,988),(48.91,-42.72,7.9,5.11,418)]:
        for j in range(num):
            x=cx+r.uniform(-a,a);y=cy+r.uniform(-b,b)
            if (abs(x)<6.526 and -.96<y<12.419) or not f.owner(x,y):continue
            if math.hypot(x+13.945,y-5.58)<1.54 or math.hypot(x-49.741,y+43.159)<1.85:continue
            if -3.5<y<.213 and 18.46<x<26:continue
            z=f.sample(x,y);d=f.sample(x,y,'d')
            if z<-7.56 or f.sample(x,y,'w')>.282:continue
            strength=clip(.556+.146*sin(x*3+y*1.64)+.272*cos(x*.84-y*.61)+.18*sin(y*.54+x*.41))
            if r.random()>strength:continue
            if d>.366:
                size=r.uniform(.68,1.942)
            else:
                size=r.uniform(.084,.318)
                if abs(x)<6.4 and -10.<y<0 and r.random()<.67:continue
            origin=V((x,y,z-r.uniform(.025,.107)*size))
            n+=1
            for k in range(r.randint(3,6)):
                a0=k*2.4+r.random()
                l=size*r.uniform(.617,1.173);off=vec(a0)
                hinge=origin+off*(l*.23)+V((0,0,l*.36))
                top=hinge+off*r.uniform(.04,.19)*l+V((0,0,r.uniform(.157,.56)*l))
                branch('新枝').branch((origin,hinge,top),[.012*l,.007*l,.0013],4,False)
                for j in range(8):
                    t=r.random();base=origin.lerp(hinge,t*2) if t<.5 else hinge.lerp(top,2*t-1)
                    w=min(.225,max(.055,.169*l))*(.74+r.random()*.518)
                    delta=vec(a0+(-1 if j%2 else 1)*r.uniform(.37,1.75),r.uniform(-.446,.329))*w
                    branch(r.choice(['青冈叶','藤叶','黄绿叶','乌青叶','藤叶'])).leaf(base,delta,w*.289,w*.112,.312,r.uniform(-.832,.835))
        if n>1550:finish('草坡迎风灌木');n=0
    finish('井院路肩')
def crowns():
    # 在主景后侧山脊以不同高度的树冠打破光秃的水平线，崖脚树顶不探入通道。
    regular=[make_pine(97+j,low=True)for j in range(3)]+[make_broad(121+j,low=True)for j in range(3)]
    terrain=surface('temple');r=random.Random(6402);spots=[]
    for cx,cy,a,b,c in [(1.617,19.01,20,5.82,412),(19.21,9.89,4.94,9.21,293),(-19.45,11.483,4.36,10.127,196),(7.87,-12.47,15.2,4.424,189)]:
        count=0
        for j in range(c):
            x=cx+a*r.uniform(-1,1);y=cy+b*r.uniform(-1,1)
            if terrain.sample(x,y,'d')<1.395 or not terrain.owner(x,y):continue
            if abs(x)<9.8 and y<14.11 and y>0:continue
            if min((math.hypot(x-u,y-v)for u,v in spots),default=8)<1.847:continue
            z=terrain.sample(x,y)
            if y<0:
                if z>-5.36 or z<-9.111:continue
                scale=(-z-.964)*r.uniform(.084,.107)
            else:
                if z<.61 or max(abs(z-terrain.sample(x+u,y+v))for u,v in [(.4,0),(-.4,0),(0,.4),(0,-.4)])>1.213:continue
                scale=r.uniform(.63,1.361)
            if x>20 and y<3:continue
            name='庙后杉阔混林%02d'%len(spots)
            scatter(r.choice(regular),THICK,name,(x,y,z-.137),(scale*.985,scale*1.06,scale),r.random()*tau,(r.uniform(-.194,.156),r.uniform(-.124,.194)))
            spots.append((x,y));count+=1
            if count>=27:break
    stamp('庙后台缘补植',len(spots))
    # 下盘道由黄土山嘴托起。原始地图的折角仅约束通行面，在崖脚补连续的坡积林。
    # 树冠避免进入盘道上空，在近坡能上望寺檐，门口回望可见低一层崖沿。
    trees=[]
    for east,north,w,h,qty in [(8.53,-38.1,16.78,11.77,2654),(15.64,-23.63,19.14,7.49,1241),
                                 (29.118,-30.268,6.537,4.487,646),(1.3,-13.8,12.8,2.2,261)]:
        for j in range(qty):
            x=east+r.uniform(-w,w);y=north+r.uniform(-h,h)
            if not terrain.owner(x,y)or terrain.sample(x,y,'d')<1.214:continue
            if min((math.hypot(x-u,y-v)for u,v in spots+trees),default=3)<1.415:continue
            z=terrain.sample(x,y)
            if z<-12.9 or (z>-.738 and x<24) or (y>-17.3 and z>-6.07):continue
            if max(abs(z-terrain.sample(x+u,y+v)) for u,v in [(.33,0),(-.33,0),(0,.33),(0,-.33)])>1.29:continue
            if y>-17.3:height=-z-r.uniform(1.15,3.342)
            elif x>25 and y>-36:height=r.uniform(1.174,3.434)
            else:height=r.uniform(1.1,3.992) if z>-6 else min(-z-2.73,r.uniform(3.042,7.193))
            scale=height/8.27
            # 低处向上伸出的枝梢不可越过紧邻的上层游路。
            if scale>.64 and terrain.sample(x,y,'d')<1.957:continue
            scatter(r.choice(regular),THICK,'山嘴坡积林%03d'%len(trees),(x,y,z-.132),
                (scale*r.uniform(.936,1.339),scale*1.069,scale),r.uniform(0,tau),(r.uniform(-.189,.212),r.uniform(-.137,.223)))
            trees.append((x,y))
    stamp('坡积林',len(trees))
def creepers():
    r=random.Random(11216)
    g,flush=batch(WALLS+'/风化枝蔓',0,'inlay',smooth=True)
    for s,x in [(1,5.669),(-1,-5.664)]:
        for st in [1.13,2.86,8.527,10.583]:
            for j in range(4):
                d=r.uniform(-.31,.354);points=[]
                hh=r.uniform(1.43,3.538)
                for p in range(23):
                    t=p/22.
                    h=-.004+t*hh
                    pos=V((x+s*(.023+.026*sin(t*14.43+j)),st+d+r.uniform(-.037,.037)+.19*sin(t*7+st+j),h))
                    points.append(pos)
                    if .7<t<.83 or r.random()<.34:continue
                    for angle in [-1,1]:
                        off=V((s*r.uniform(.046,.148),r.uniform(.055,.152)*angle,r.uniform(-.07,.054)))
                        g(r.choice(['藤叶','藤叶','乌青叶','老叶'])).leaf(pos,off,.044,.012,.23,r.uniform(.33,1.43))
                g('新枝').branch(points,[.009-.00029*j for j in range(23)],4,False)
    flush('板脚枯藤')
def brick_dust():
    # 以几何坐标而非每砖局部坐标分布磨损。低饱和灰白灰缝和磨痕保留稀疏红色。
    for name in ['砖一','砖二','砖三','砖四','铜锈','褪朱木','黄褐木','原木','深木','横木','檐椽','顺木','灰瓦','灰褐瓦','赤褐瓦']:
        if name not in MAT:continue
        m=MAT[name];tree=m.node_tree;ln=tree.links.new
        def node(kind,pos):
            q=tree.nodes.new('ShaderNode'+kind);q.location=pos;return q
        bs=next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED')
        slot=bs.inputs['Base Color']
        if slot.links:upstream=slot.links[0].from_socket
        else:
            flat=node('RGB',(339,1981));flat.outputs[0].default_value=slot.default_value
            upstream=flat.outputs[0]
        p=node('NewGeometry',(-171,2637))
        def noise(scale,pos):
            q=node('TexNoise',pos);q.inputs['Scale'].default_value=scale
            q.inputs['Detail'].default_value=7.4;q.inputs['Roughness'].default_value=.657
            ln(p.outputs['Position'],q.inputs[0])
            return q.outputs[0]
        def mix(prev,factor,color,kind,at):
            obj=node('MixRGB',at);obj.blend_type=kind;ln(prev,obj.inputs[1])
            if isinstance(factor,float):obj.inputs[0].default_value=factor
            else:ln(factor,obj.inputs[0])
            obj.inputs[2].default_value=color
            return obj.outputs[0]
        brick=name.startswith('砖')
        tile='瓦'in name
        wood=not brick and not tile and name!='铜锈'
        factor=node('Math',(617,2490));factor.operation='ADD'
        ln(noise(.78 if brick else 1.12,(153,2690)),factor.inputs[0]);ln(noise(18.7 if not tile else 10.29,(152,2258)),factor.inputs[1])
        remap=node('MapRange',(874,2517));remap.interpolation_type='SMOOTHERSTEP'
        ln(factor.outputs[0],remap.inputs[0])
        for i,v in enumerate((.936 if brick else .883,1.36 if not tile else 1.26,.039 if brick else .076,.284 if wood else .466),1):remap.inputs[i].default_value=v
        if brick:
            color=linear('957f6e')
            prev=mix(upstream,1.,(.734,.891,.943,1),'MULTIPLY',(848,1897))
        elif wood:
            color=linear('807466')
            prev=mix(upstream,1.,(.654,.718,.784,1),'MULTIPLY',(848,1897))
        elif tile:color=linear('6a6736');prev=upstream
        else:color=linear('785b3e');prev=upstream
        final=mix(prev,remap.outputs[0],color,'MIX',(1159,2218))
        if wood:
            # 墙脚积湿的毛细水线。约半米高，以全场同一标高分布，旧料上升深浅随板而变。
            xyz=node('SeparateXYZ',(335,3001));ln(p.outputs['Position'],xyz.inputs[0])
            height=node('Math',(557,3001));height.operation='ADD'
            ln(xyz.outputs[2],height.inputs[0]);ln(noise(6.61,(249,3431)),height.inputs[1])
            stain=node('MapRange',(794,3110));stain.interpolation_type='SMOOTHERSTEP'
            ln(height.outputs[0],stain.inputs[0])
            for i,v in enumerate((.51,.998,.86,0.),1):stain.inputs[i].default_value=v
            final=mix(final,stain.outputs[0],(.418,.563,.38,1),'MULTIPLY',(1452,2792))
        ln(final,slot)
def add():
    stone_walk();brush();crowns();creepers();brick_dust()
