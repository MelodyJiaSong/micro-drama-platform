"""专用于十里坡与庙坪的 Blender 建造工具。米制、Z 向上，无窗口依赖。"""
from spatial import *
import bpy,bmesh,random,hashlib,time
from mathutils import Vector as V,Euler,Matrix,Quaternion
from math import tau,pi,sin,cos,sqrt,atan2,radians,exp,log
START=time.time()
def stamp(*args):print(f'{time.time()-START:7.2f}',*args,flush=True)
MAT={}; GROUP={}; OBJS={}; ANCH={k:{} for k in TITLES}; VIEWS={k:{} for k in TITLES}
def col(name):
    if isinstance(name,bpy.types.Collection):return name
    if name not in GROUP:
        g=bpy.data.collections.new(name.split('/')[-1])
        owner=col(name.rsplit('/',1)[0]) if '/' in name else bpy.context.scene.collection
        owner.children.link(g);GROUP[name]=g
    return GROUP[name]
def link(name,data,group,pos=(0,0,0),lod=2,role='set'):
    o=bpy.data.objects.new(name,data)
    col(group).objects.link(o);o.location=pos
    o['层级']=lod;o['功能']=role
    return o
def anchor(card,key,obj,pos=None):
    if pos is None:pos=obj.location
    a=ANCH[card]
    if key in a:raise KeyError(key)
    a[key]=[obj.name,*[round(float(i),5) for i in pos]]
    return obj
def target(card,name,pos):
    o=link(name,None,'80 · 实测标点',pos,0,'mark')
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.085
    o.hide_render=True
    return anchor(card,name,o,pos)
def mesh(name,v,f,material,group,lod=2,role='set',bevel=0,smooth=False,org=None):
    if not len(v) or not len(f):return None
    m=bpy.data.meshes.new(name)
    if org is not None:
        if isinstance(v,np.ndarray):v=v-np.array(org)
        else:v=[(x-org[0],y-org[1],z-org[2])for x,y,z in v]
    m.from_pydata(v.tolist()if isinstance(v,np.ndarray)else v,[],f.tolist() if isinstance(f,np.ndarray) else f)
    m.update()
    o=link(name,m,group,(0,0,0)if org is None else org,lod,role)
    if material:
        if isinstance(material,str):material=MAT[material]
        m.materials.append(material)
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    if bevel>0:
        mod=o.modifiers.new('磨边','BEVEL')
        mod.limit_method='ANGLE';mod.angle_limit=.36;mod.width=bevel;mod.segments=2
        mod.harden_normals=True
    return o
def rotation(a):
    if a is None:return None
    if isinstance(a,Matrix):return a.to_3x3()
    if isinstance(a,(float,int)):return Matrix.Rotation(a,3,'Z')
    if isinstance(a,Quaternion):return a.to_matrix()
    return Euler(a).to_matrix()
def along(a,b):
    return (V(b)-V(a)).to_track_quat('Z','Y')
def orient(v):
    return V(v).normalized().to_track_quat('Z','Y')
TAU={}
def circle(n):
    if n not in TAU:TAU[n]=[(cos(tau*k/n),sin(tau*k/n))for k in range(n)]
    return TAU[n]
class Geo:
    def __init__(self):
        self.v=[];self.f=[]
    def add(self,v,f):
        n=len(self.v);self.v.extend(v)
        self.f.extend([tuple(n+j for j in q)for q in f])
    def item(self,*args,**kw):
        name,mat,grp,*rest=args
        return mesh(name,self.v,self.f,mat,grp,*rest,**kw)
    def clear(self):
        self.v.clear();self.f.clear()
    def box(self,p,d,rot=None,tilt=None):
        a,b,c=[q*.5 for q in d];x,y,z=p
        v=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
        if tilt is not None:v=[(u,w,h+tilt[j])for j,(u,w,h) in enumerate(v)]
        if rot is not None:
            r=rotation(rot)
            v=[tuple(r@V(o)+V(p))for o in v]
        else:v=[(x+u,y+w,z+h) for u,w,h in v]
        self.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        return self
    def spar(self,a,b,w,t=None):
        return self.box((V(a)+V(b))*.5,(w,t or w,(V(a)-V(b)).length),along(a,b))
    def join(self,first,n,rows,wrap=True,caps=False):
        for j in range(rows-1):
            q=first+j*n
            self.f.extend((q+k,q+(k+1)%n,q+n+(k+1)%n,q+n+k)for k in range(n if wrap else n-1))
        if caps:
            q=first+(rows-1)*n
            self.f.extend([tuple(range(first+n-1,first-1,-1)),tuple(range(q,q+n))])
        return self
    def spin(self,p,profile,n=24,rot=None,caps=True,scale=(1,1,1),flutter=0):
        s=len(self.v);r=rotation(rot)
        x,y,z=p
        a,b,c=scale
        for rad,h in profile:
            for j,(u,v) in enumerate(circle(n)):
                w=rad*(1+flutter*(.3*cos(5*tau*j/n)+.7*sin(7*tau*j/n+h)))
                q=(a*w*u,b*w*v,c*h)
                if r is not None:q=r@V(q)
                self.v.append((q[0]+x,q[1]+y,q[2]+z))
        return self.join(s,n,len(profile),caps=caps)
    def pole(self,a,b,r,w=None,n=10,caps=True):
        return self.spin(a,[(r,0),(w if w is not None else r,(V(b)-V(a)).length)],n,along(a,b),caps)
    def branch(self,path,radii,n=8,caps=True):
        first=len(self.v);line=[V(p)for p in path]
        old=None
        for j,(p,r) in enumerate(zip(line,radii)):
            r=float(r)
            vec=(line[min(len(path)-1,j+1)]-line[max(0,j-1)]).normalized()
            axis=vec.orthogonal().normalized() if old is None else (old-vec.dot(old)*vec).normalized()
            cross=vec.cross(axis).normalized()
            for u,v in circle(n):self.v.append(tuple(p+(r*u)*axis+(r*v)*cross))
            old=axis
        return self.join(first,n,len(line),caps=caps)
    def ball(self,p,r,rot=None,n=12,m=None,flutter=0):
        m=m or max(4,n//2)
        profile=[(max(.003,sin(pi*i/m)),-cos(pi*i/m))for i in range(m+1)]
        return self.spin(p,profile,n,rot,True,(r,)*3 if isinstance(r,(int,float)) else r,flutter)
    def leaf(self,p,delta,width,bend=.05,fold=.12,roll=0):
        q=V(p);v=V(delta);n=v.normalized()
        w=n.cross(V((0,0,1)))
        if w.length<.0001:w=V((1,0,0))
        w=Quaternion(n,roll)@w.normalized()
        h=w.cross(n)
        a=q+v*.33+h*bend
        b=q+v*.72+h*(.75*bend)
        side=w*width;fd=h*fold*width
        self.add([tuple(p)for p in (q,a-side-fd,a,a+side-fd,b-side*.81-fd,b,b+side*.81-fd,q+v)],
            [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)])
        return self
def batch(group,lod=2,role='set',bevel=0,smooth=False):
    bufs={}
    def add(mat):
        if mat not in bufs:bufs[mat]=Geo()
        return bufs[mat]
    def flush(name,org=None):
        result=[g.item(name+' · '+str(m),m,group,lod,role,bevel,smooth,org)for m,g in bufs.items()if g.v]
        bufs.clear()
        return result
    return add,flush
