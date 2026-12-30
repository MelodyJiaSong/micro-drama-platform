"""G02 的细叶与水珠，落在 G01 至 G03 之间同一条路旁。"""
from atelier import *
from finish import init,simple
def dew():
    root='03 · 乔灌/05 · 路旁露草'
    q=at('hill',50.21,-24.753)
    r=random.Random(56721)
    m,node,plug,bs,mix,mathnode=init('露水','D6E1E6',.026)
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Transmission Weight'].default_value=1
    simple('叶脉','334F1F','97B258',125,.313,0,.000013,.12,.166)
    simple('阔叶小蓼','163220','507527',61,.318,0,.000019,.36,.124)
    base=V((50.21,-24.753,q+.231))
    a=V((.8643,.50294,-.033))
    b=V((.50294,-.8643,0))
    z=V((0,0,1))
    def leaf(u,v=0):
        return base+a*u+b*v+z*(-3.115*u*u-12*v*v+.00041*cos(40*u+3.182*v))
    g,out=batch(root,1,'soft',smooth=True)
    start=leaf(-.139)
    g('新枝').branch([start+V((-.043,.012,-.213)),start+V((-.014,.008,-.073)),start,leaf(-.109)],[.0026,.0021,.0016,.00073],10)
    for j in range(18):
        ang=j*2.398
        h=r.uniform(.109,.21)
        p=start+V((-.031,.006,-.193))
        v=V((.18*cos(ang),.18*sin(ang),h))
        g(r.choice(['新禾','黄绿叶','阔叶小蓼'])).leaf(p,v,r.uniform(.009,.027),r.uniform(.024,.072),.133,ang*.766)
    for k in range(35):
        u=k*.007-.14
        w=.024*sin(.02+3.095*k/34)**.78
        for v1,v2 in [(-w,-w*.34),(-w*.34,0),(0,.34*w),(.34*w,w)]:
            g('阔叶小蓼').add([leaf(u,v1),leaf(u,v2),leaf(u+.007,v2),leaf(u+.007,v1)],[(0,1,2,3)])
        g('叶脉').pole(leaf(u),leaf(u+.007),.00051-.00039*k/35,.00051-.00039*(k+1)/35,6,False)
        if k%3==1:
            for side in (-1,1):
                terminal=min(.098,u+.024)
                g('叶脉').pole(leaf(u)+z*.0002,leaf(terminal,side*w*.91)+z*.0002,.000145,.000041,5,False)
    for u,v,diameter in [(.0359,0,.0065),(.057,-.009,.0024),(-.051,.008,.00289)]+[(r.uniform(-.11,.067),r.uniform(-.009,.009),r.uniform(.0005,.00164))for j in range(32)]:
        g('露水').ball(leaf(u,v)+z*diameter*.323,(.56*diameter,.54*diameter,.456*diameter),n=24,m=14)
    obs=out('路边露草',base)
    anchor('hill','路边露草',next(z for z in obs if '阔叶小蓼' in z.name),base)

