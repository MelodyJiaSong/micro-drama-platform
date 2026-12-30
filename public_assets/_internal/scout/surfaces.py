"""Material layers and atmospheric perspective shared by the mill, cistern and timber buildings.
Every noise input uses metres or a sky direction. The generated files require no external maps.
"""
from math import sin,cos,tau,pi
import bpy
from palette import rgb


class Graph:
    def __init__(self,tree):
        self.tree=tree
        self.link=tree.links.new

    def node(self,kind,x,y,title):
        n=self.tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=title
        return n

    def linear(self,a,b,lo,hi,v,x,y,title):
        n=self.node('MapRange',x,y,title)
        n.clamp=True
        n.inputs['From Min'].default_value=a
        n.inputs['From Max'].default_value=b
        n.inputs['To Min'].default_value=lo
        n.inputs['To Max'].default_value=hi
        self.link(v,n.inputs['Value'])
        return n.outputs[0]

    def tint(self,color,second,fac,x,y,title,mode='MULTIPLY'):
        n=self.node('MixRGB',x,y,title)
        n.blend_type=mode
        for pin,value in zip(n.inputs,[fac,color,second]):
            if isinstance(value,str):
                pin.default_value=(*rgb(value),1.)
            elif isinstance(value,(float,int)):
                pin.default_value=value
            else:self.link(value,pin)
        return n.outputs[0]

    def noise(self,coord,xyz,frequency,x,y,title):
        v=self.node('VectorMath',x,y,'方向与尺度')
        v.operation='MULTIPLY'
        self.link(coord,v.inputs[0])
        v.inputs[1].default_value=xyz
        n=self.node('TexNoise',x+211,y,title)
        n.inputs['Scale'].default_value=frequency
        n.inputs['Detail'].default_value=5.5
        n.inputs['Roughness'].default_value=.635
        self.link(v.outputs[0],n.inputs['Vector'])
        return n.outputs['Fac']

    def axis(self,v,kind,x,y):
        split=self.node('SeparateXYZ',x,y,'标高')
        self.link(v,split.inputs[0])
        return split.outputs[kind]


def sky(s,haze='e5ece4',blue='7999ae'):
    tree=s.scene.world.node_tree
    g=Graph(tree)
    bg=next(n for n in tree.nodes if n.type=='BACKGROUND')
    bg.location=(500,80)
    next(n for n in tree.nodes if n.type=='OUTPUT_WORLD').location=(790,80)
    v=g.node('TexCoord',-1180,130,'天球').outputs['Generated']
    h=g.axis(v,'Z',-912,200)
    sun=g.linear(-.05,-.59,0,1,h,-672,270,'近地层亮度')
    c=g.tint(haze,blue,sun,-363,258,'晨光渐变','MIX')
    noise=g.noise(v,(1.15,1.04,2.83),2.65,-956,-171,'薄云')
    cloud=g.linear(.489,.721,0,.6,noise,-416,-232,'云量')
    c=g.tint(c,'fffaf2',cloud,5,176,'层云','MIX')
    g.link(c,bg.inputs[0])


def finish(s,kind='mill'):
    """Age the timber, change the saturation of the stone near wet edges and shade distant ridges."""
    sky(s)
    cistern=kind=='cistern'
    for m in tuple(bpy.data.materials):
        key=m.get('类别')
        if not key or not m.node_tree:continue
        tree=m.node_tree
        bsdf=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bsdf or not bsdf.inputs['Base Color'].is_linked:continue
        g=Graph(tree)
        c=bsdf.inputs['Base Color'].links[0].from_socket
        wood=key in ('wood','beam','cedar','drift','bark')
        stone=key in ('road','stone','warm','wet','rock','slate','basalt','lime','white','red','brick')
        landscape=key in ('moss','turf','leaf','herb','reed','grass','autumn','bark','rock','slate')
        water=key in ('water','shallows')
        if not (wood or stone or landscape or water):continue
        bsdf.location=(1670,261)
        next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(2050,261)
        pos=g.node('NewGeometry',-383,816,'整座场地共用米制坐标').outputs['Position']
        if wood:
            v=next(n for n in tree.nodes if n.type=='MAPPING').outputs[0]
            n=g.noise(v,(1.0,1.0,1.0),65.7,-352,1128,'管孔与年轮')
            f=g.linear(.268,.716,.99,.18,n,105,1106,'木材氧化层')
            c=g.tint(c,'473a31',f,338,484,'深浅木丝')
            c=g.tint(c,'b4ada9',.46,564,466,'木材褪色')
        if stone:
            noise=g.noise(pos,(1.43,1.56,.46),1.72,-247,863,'长期雨痕')
            f=g.linear(.319,.714,.82,.0,noise,231,868,'渗水程度')
            c=g.tint(c,'634f36' if cistern else '786149',f,468,721,'石材雨蚀')
            h=g.axis(pos,'Z',4,1306)
            if cistern:
                wet=g.node('Math',247,1301,'积水上浸')
                wet.operation='ADD'
                g.link(h,wet.inputs[0])
                g.link(noise,wet.inputs[1])
                f=g.linear(.418,1.345,1.,.104,wet.outputs[0],462,1237,'旧水线')
                c=g.tint(c,'334c3e' if key not in ('road','stone') else '777b64',f,681,1002,'潮痕与藻类')
                if key in {'road','stone','wet'}:
                    n=next(q for q in tree.nodes if q.type=='TEX_NOISE')
                    rough=g.linear(.282,.709,.195,.487,n.outputs['Fac'],753,-117,'湿处粗糙度')
                    g.link(rough,bsdf.inputs['Roughness'])
                    bsdf.inputs['Coat Weight'].default_value=.43
                    bsdf.inputs['Coat Roughness'].default_value=.186
            elif kind=='mill' and key in ('road','stone','rock','wet','lime'):
                f=g.linear(1.37,2.247,.754,0.,h,454,1187,'近地返潮')
                c=g.tint(c,'59634b',f,680,906,'青苔和沉积')
        if water:
            c=g.tint(c,'212f22' if cistern else '55645a',.916 if cistern else .731,640,641,'深水色')
            bsdf.inputs['IOR'].default_value=1.333
            bsdf.inputs['Coat Weight'].default_value=.77
            bsdf.inputs['Coat Roughness'].default_value=.085 if cistern else .13
        if landscape:
            distance=g.node('CameraData',417,-627,'距摄影机').outputs['View Distance']
            f=g.linear(18.,86.,.0,.69,distance,837,-578,'谷中薄雾')
            c=g.tint(c,'526668',f,1148,535,'远山透气度','MIX')
            bsdf.inputs['Emission Color'].default_value=(*rgb('b6c5ca'),1)
            em=g.linear(19,107,0,.196,distance,1231,-326,'天光散射')
            g.link(em,bsdf.inputs['Emission Strength'])
        g.link(c,bsdf.inputs['Base Color'])


def valley(s,x,y,z,h):
    """Dense rippled ridgelines and a branching fringe, all stored as real geometry."""
    for j,mat in enumerate(['leaf','moss','slate']):
        a0=28.84+11.926*j
        verts=[]
        faces=[]
        m=341
        for i in range(14):
            for k in range(m):
                t=tau*k/m
                w=t+1.344*j
                rr=a0+i*1.61+1.14*sin(4*w)+.85*cos(7*w+i*.177)
                ridge=h*(.73+.437*j+.18*sin(6*w)+.12*cos(9*w)+.029*sin(16*w)+.024*cos(33*w))
                q=1-abs((i-8.63)/8.63)**1.436
                v=z-2.05+ridge*q+s.r(-.013,.012)*q*h
                verts.append((x+rr*cos(t),y+rr*sin(t),v))
                if i:
                    p= (i-1)*m+k
                    end=(i-1)*m+(k+1)%m
                    faces.append((p,p+m,end+m,end))
        s.mesh('山谷 · 林缘',verts,faces,mat,smooth=True)


def brush(s,whorls,z,hue='leaf',label='河岸灌丛'):
    """Irregular spherical shoot clusters with folded leaves and a rough core, no camera planes."""
    from dressing import leaves
    V=[]
    F=[]
    L=[]
    for x,y,r in whorls:
        h=z(x,y)
        m=s.r(.527,.834)
        index=len(V)
        for i in range(7):
            a=pi*(i/6-.5)
            for j in range(15):
                t=tau*j/15
                f=s.r(.811,1.137)*r
                xx=x+f*cos(t)*cos(a)
                yy=y+f*.835*sin(t)*cos(a)
                zz=h+(.26+sin(a)*m)*f
                V.append((xx,yy,zz))
                if i:
                    p=index+15*(i-1)+j
                    b=index+15*(i-1)+(j+1)%15
                    F.append((p,b,b+15,p+15))
                if i>2:
                    L.append((xx,yy,zz,s.r(.11,.197),s.r(.037,.072)))
    if V:
        s.mesh(label+' · 内层',V,F,hue,smooth=True)
        leaves(s,label+' · 叶尖',L,'herb' if hue=='leaf' else 'leaf')
        next(o for o in reversed(list(s.active.objects)) if o.name.startswith(label+' · 叶尖'))['微细叶面']=True
