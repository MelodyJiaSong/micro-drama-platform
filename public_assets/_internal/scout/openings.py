"""Detail reusable apertures, without placing a solid wall inside the opening."""
from math import pi,cos,sin
from blocks import sides


def arch(s,label,center,rise,width,thick,height,mat='stone',trim='warm',rim=.24,parts=15):
    """Semicircular opening in an east-west wall. center is the opening sill."""
    x,y,z=center
    r=width/2
    top=z+rise+r
    assert height>r+rise
    for sign in [-1,1]:
        s.box(label+' · 拱脚',(x+sign*(r+rim/2),y,z+rise/2),(rim,thick+.08,rise),trim,.012)
    for k in range(parts):
        a=k*pi/parts
        b=(k+1)*pi/parts
        s.arc(label+' · 券石',(x,y,z+rise),r,r+rim,thick+.081,trim,a+.001,b-.001,3)
        xa,xb=x+r*cos(a),x+r*cos(b)
        za,zb=z+rise+r*sin(a),z+rise+r*sin(b)
        pts=[(u,y+d,h) for d in (thick/2,-thick/2) for u,h in
             ((xb,zb),(xa,za),(xa,z+height),(xb,z+height))]
        s.mesh(label+' · 拱肩',pts,sides(4),mat)
    for i in [-1,1]:
        s.box(label+' · 边墙',(x+i*(r+rim*.5),y,z+(height+rise)*.5),
              (rim,thick,height-rise),mat,.003)


def turn_arch(s,label,center,yaw,*args,**kwargs):
    """Rotate a complete opening about a specified sill (e.g. a north-south arcade)."""
    from mathutils import Quaternion,Vector
    start=len(s.active.objects)
    arch(s,label,(0,0,0),*args,**kwargs)
    rot=Quaternion((0,0,1),yaw)
    for i in range(start,len(s.active.objects)):
        obj=s.active.objects[i]
        obj.location=Vector(center)+rot@obj.location
        obj.rotation_euler=(rot@obj.rotation_euler.to_quaternion()).to_euler()


def pitched(s,x,y,z,w,d,pitch,mat='slate',rafters=8,trim='beam'):
    """Two-pitch roof, ridge east-west. z is eaves elevation and pitch the total rise."""
    from math import atan2,hypot
    for side in [-1,1]:
        angle=atan2(pitch,d/2)
        roof=s.box('坡顶',(x,y+d*.25*side,z+pitch/2),(w,hypot(d/2,pitch)+.06,.17),mat,.012)
        roof.rotation_euler.x=-side*angle
        for j in range(rafters+1):
            a=x-w*.47+j*w*.94/rafters
            s.beam('椽条',(a,y,z+pitch-.143),(a,y+side*d*.5,z-.146),.127,.172,trim)
        s.box('檐口',(x,y+side*d*.5,z-.097),(w+.03,.14,.25),trim)
    s.box('正脊',(x,y,z+pitch+.1),(w+.19,.245,.175),trim,.017)
    for offset in [-1,1]:
        pts=[(x+offset*w*.46+dx,y+dy,z+dz) for dx in [-.06,.06] for dy,dz in
             [(-d*.496,-.03),(d*.496,-.03),(0,pitch)]]
        s.mesh('三角山墙',pts,sides(3),trim)
