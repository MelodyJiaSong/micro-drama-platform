"""十里坡路边长叶，横向卷曲、纵脉和接触叶面的露滴由毫米级网格共同构成。"""
from atelier import *
from finish import init,simple
def dew():
    root='03 · 乔灌/05 · 路旁露草'
    q=at('hill',50.21,-24.753)
    r=random.Random(56721)
    m,node,plug,bs,mix,mathnode=init('露水','F7FCFF',.031)
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Transmission Weight'].default_value=1
    simple('叶脉','223D21','678547',362,.433,0,.000028,.039,.087)
    simple('阔叶小蓼','0B241C','375D24',127,.481,0,.000024,.081,.095)
    base=V((50.21,-24.753,q+.232))
    a=V((.575,.818,-.012))
    b=V((.818,-.575,-.468))
    z=V((0,0,1))
    def width(u):
        return .0207*max(.00002,cos(pi*u/.288))**.731
    def leaf(u,f=0):
        v=width(u)*f
        return base+a*u+b*v+z*(-2.47*u*u-4.2*v*v+.00029*sin(55*u+2.14*f)+.000088*cos(48.31*f)+.00056*exp(-abs(f)*28)+.018*cos(u*47)*v)
    g,out=batch(root,1,'soft',smooth=True)
    start=leaf(-.141)
    origin=start+V((-.081,-.032,-.218))
    g('新枝').branch([origin,start+V((-.025,-.015,-.048)),start,leaf(-.109)],[.0026,.0021,.0016,.00073],10)
    for j in range(14):
        ang=j*2.398
        v=V((.173*cos(ang),.173*sin(ang),r.uniform(.117,.195)))
        g(r.choice(['新禾','黄绿叶'])).leaf(origin,v,r.uniform(.009,.023),r.uniform(.024,.059),.133,ang*.766)
    blade=g('阔叶小蓼')
    steps=174
    for j in range(steps+1):
        u=.284*(j/steps-.5)
        for f in range(-32,33):blade.v.append(tuple(leaf(u,f/32)))
    blade.join(0,65,steps+1,wrap=False)
    for k in range(-11,12):
        f=k/12
        points=[];radii=[]
        for j in range(107):
            u=.249*(j/106-.5)
            pt=leaf(u,f+.009*sin(k+u*51))
            points.append(pt)
            radii.append((.000211 if not k else .000044 if k%3 else .000073)*(1-.583*j/106))
        g('叶脉').branch(points,radii,7)
    # 椭圆的底面贴合中脉两侧，厚度从边缘的弯月面向珠心增加。
    def drop(u,f,d):
        body=g('露水');off=len(body.v);n=64;m=28
        for j in range(m+1):
            v=(j/m)**1.29
            rho=cos(v*pi/2)*(.858+.241*sin(pi*min(1,v*2.13)))+.002
            height=(sin(v*pi/2)-.041)*d*.628
            for k in range(n):
                ang=tau*k/n
                du=d*.543*cos(ang)*rho
                delta=d*.42*sin(ang)*rho
                p=leaf(u+du,f+delta/width(u+du))
                p=p.lerp(leaf(u,f)+a*du+b*delta,v)
                body.v.append(tuple(p+z*height))
        # a 与 b 成左手系，反转环绕次序。
        for j in range(m+1):
            start=off+j*n
            body.v[start:start+n]=body.v[start:start+n][::-1]
        body.join(off,n,m+1,caps=True)
    drop(.028,.274,.0135)
    for u,f,d in [(-.066,-.366,.00074),(.061,.641,.00049),(-.049,.048,.00046)]:drop(u,f,d)
    obs=out('路边露草',base)
    o=next(z for z in obs if '阔叶小蓼' in z.name)
    mod=o.modifiers.new('薄叶表皮','SOLIDIFY');mod.thickness=.000212;mod.offset=-1
    anchor('hill','路边露草',o,base)
