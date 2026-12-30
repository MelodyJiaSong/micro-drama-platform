"""Metre-scale construction primitives for standalone editable location studies."""
from __future__ import annotations
import bpy
from math import sin, cos, atan2, pi, tau, radians, ceil
from random import Random
from mathutils import Vector, Matrix
from palette import material, rgb

VIEWS = ('front','reverse','side','wide','overhead')
LABELS = ('正向','反向','侧向','广角','俯视')


def loop(n):
    return [tau*i/n for i in range(n)]


def interpolate(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def sides(n, tiers=2, cap=True):
    ends=[tuple(reversed(range(n))),tuple(range(n*(tiers-1),n*tiers))] if cap else []
    return ends+[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)
                 for k in range(tiers-1) for i in range(n)]


def align(a,b):
    d=Vector(b)-Vector(a)
    return d.length, d.to_track_quat('Z','Y')


class Stage:
    def __init__(self, key, name):
        self.key=key
        self.rnd=Random(int(key[3:])*9637)
        self.r=self.rnd.uniform
        self.layout={'units':'m','axes':'X=east Y=north Z=up','zones':[],'cameras':[],
                     'anchors':[],'ports':[],'mask':[]}
        self.scene=bpy.context.scene
        self.scene.name=key+' · '+name
        self.scene.unit_settings.system='METRIC'
        self.scene.unit_settings.scale_length=1.0
        self.scene.render.resolution_x=1920
        self.scene.render.resolution_y=1080
        self.scene.render.resolution_percentage=100
        self.scene.render.engine='CYCLES'
        self.scene.cycles.samples=48
        self.scene.cycles.use_denoising=True
        self.scene.world=bpy.data.worlds.new('环境天光')
        if not self.scene.world.node_tree:
            self.scene.world.use_nodes=True
        self.sunset='fff0d8'
        self.layers={}
        self.group('地形')
        self.cache={}

    def group(self, name):
        if name not in self.layers:
            coll=bpy.data.collections.new(f'{len(self.layers)+1:02} · {name}')
            self.scene.collection.children.link(coll)
            self.layers[name]=coll
        self.active=self.layers[name]

    def item(self, label, data, loc, q=None):
        obj=bpy.data.objects.new(label,data)
        self.active.objects.link(obj)
        obj.location=loc
        if q is not None:
            obj.rotation_mode='QUATERNION'
            obj.rotation_quaternion=q
        return obj

    def mesh(self, label, verts, faces, mat, loc=(0,0,0), q=None, bevel=0, axis=2, smooth=False, token=None):
        # Keep real metres in local geometry, including for the procedural texture coordinates.
        if token and token in self.cache:
            data=self.cache[token]
        else:
            data=bpy.data.meshes.new(label)
            data.from_pydata(verts,[],faces)
            data.update()
            data.materials.append(material(mat,axis))
            if smooth:
                data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
            if token:
                self.cache[token]=data
        obj=self.item(label,data,loc,q)
        if bevel>0:
            cut=obj.modifiers.new('磨边','BEVEL')
            cut.width=bevel
            cut.segments=2
            cut.limit_method='ANGLE'
            cut.harden_normals=True
        return obj

    def box(self, label, pos, size, mat='stone', bevel=.015, yaw=0, q=None):
        a,b,c=(float(s)*.5 for s in size)
        assert min(a,b,c)>0, (label,size)
        pts=[(x,y,z) for z in (-c,c) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        obj=self.mesh(label,pts,sides(4),mat,pos,q,min(bevel,min(a,b,c)*.25),
                      size.index(max(size)),token=(mat,a,b,c))
        if yaw:
            obj.rotation_euler[2]=yaw
        return obj

    def floor(self, label, x0,y0,x1,y1,z, mat='stone', depth=.24, bevel=.009):
        return self.box(label,((x1+x0)/2,(y1+y0)/2,z-depth/2),(x1-x0,y1-y0,depth),mat,bevel)

    def beam(self, label,a,b,w,d=None,mat='wood',bevel=.008):
        length,q=align(a,b)
        return self.box(label,interpolate(a,b,.5),(w,d or w,length),mat,bevel,q=q)

    def tube(self, label,a,b,r,mat='wood',r2=None,n=16,bevel=.002):
        h,q=align(a,b)
        r2=r if r2 is None else r2
        assert h>0 and min(r,r2)>0
        ring=loop(n)
        pts=[(cos(i)*s,sin(i)*s,z) for z,s in [(-h/2,r),(h/2,r2)] for i in ring]
        token=(mat,'tube',n,r,r2,round(h,6))
        return self.mesh(label,pts,sides(n),mat,interpolate(a,b,.5),q,bevel,token=token)

    def post(self, label,x,y,bottom,top,r,mat='wood',**kwargs):
        return self.tube(label,(x,y,bottom),(x,y,top),r,mat,**kwargs)

    def hoop(self, label,center,r1,r2,depth,mat='iron',axis='Z',n=36,bevel=.003):
        axisv=Vector({'Z':(0,0,1),'X':(1,0,0),'Y':(0,1,0)}[axis])
        return self.arc(label,center,r1,r2,depth,mat,0,2*pi,n,axisv,bevel)

    def arc(self,label,center,r1,r2,depth,mat='stone',start=0,end=pi,n=18,normal=(0,-1,0),bevel=.005):
        # Planar arc, with world Z as the high point for an upright arch.
        z=Vector(normal).normalized()
        u=(Vector((0,0,1)).cross(z)).normalized() if abs(z.z)<.99 else Vector((1,0,0))
        v=z.cross(u)
        pts=[]
        for i in range(n+1):
            t=start+(end-start)*i/n
            vec=u*cos(t)+v*sin(t)
            for rad,k in [(r1,-.5),(r1,.5),(r2,.5),(r2,-.5)]:
                pts.append(vec*rad+z*depth*k)
        full=end-start>=tau-.0001
        faces=sides(4,n+1,cap=not full)
        if full:
            pts=pts[:-4]
            faces=[tuple(j%len(pts) for j in f) for f in faces]
        return self.mesh(label,pts,faces,mat,center,bevel=bevel)

    def slab(self,label,ps,width,depth,mat='road',bevel=.01):
        # Pairs at each station are left and right outside edges. Preserve the walking profile.
        verts=[]
        for i,p in enumerate(ps):
            tangent=Vector(ps[min(i+1,len(ps)-1)])-Vector(ps[max(i-1,0)])
            left=Vector((-tangent.y,tangent.x,0)).normalized()*(float(width[i] if isinstance(width,list) else width)*.5)
            for x,h in [(1,-depth),(1,0),(-1,0),(-1,-depth)]:
                verts.append(Vector(p)+left*x+Vector((0,0,h)))
        return self.mesh(label,verts,sides(4,len(ps)),mat,bevel=bevel)

    def wall(self,label,a,b,h,t,mat='stone',bevel=.015):
        length=(Vector(b[:2])-Vector(a[:2])).length
        z=a[2] if len(a)==3 else 0
        x,y=interpolate(a[:2],b[:2],.5)
        return self.box(label,(x,y,z+h/2),(length,t,h),mat,bevel,atan2(b[1]-a[1],b[0]-a[0]))

    def blocks(self,label,a,b,rows,t=.35,rise=.28,length=.72,mats=('stone','stone','warm')):
        dist=(Vector(b[:2])-Vector(a[:2])).length
        yaw=atan2(b[1]-a[1],b[0]-a[0])
        z=a[2] if len(a)==3 else 0
        for k in range(rows):
            start=0
            while start<dist-.005:
                size=length*self.r(.64,1.35)*(.52 if start==0 and k%2 else 1)
                if start+size>dist-length*.4:
                    size=dist-start
                x,y=interpolate(a[:2],b[:2],(start+.5*size)/dist)
                self.box(label,(x,y,z+(k+.5)*rise),(max(.01,size-.006),t*self.r(.96,1.04),rise-.006),self.rnd.choice(mats),.014,yaw)
                start+=size

    def rail(self,label,a,b,span=1.85,h=1.02,mat='wood',th=.1,levels=(.45,.94)):
        n=ceil((Vector(b)-Vector(a)).length/span)
        for i in range(n+1):
            x,y,z=interpolate(a,b,i/n)
            self.box(label+' · 柱',(x,y,z+h/2),(th,th,h),mat,.008)
        for m in levels:
            self.beam(label+' · 栏',(*a[:2],a[2]+m*h),(*b[:2],b[2]+m*h),th*.75,th*.75,mat)

    def rock(self,label,center,rad,mat='rock',n=8,detail=.18):
        a,b,c=rad
        pts=[]
        ang=self.r(0,pi)
        for z,radius in [(-.95,.46),(-.39,.96),(.46,.88),(.95,.4)]:
            for t in loop(n):
                j=t+ang+self.r(-.085,.085)
                rr=radius*(1+self.r(-detail,detail))
                pts.append((a*rr*cos(j),b*rr*sin(j),c*(z+self.r(-.1,.1))))
        return self.mesh(label,pts,sides(n,4),mat,center)

    def ground(self,label,bounds,z,mat='turf',n=32,m=28):
        x0,y0,x1,y1=bounds
        pts=[]
        for j in range(m+1):
            for i in range(n+1):
                x=x0+(x1-x0)*i/n
                y=y0+(y1-y0)*j/m
                pts.append((x,y,z(x,y)))
        faces=[(a,a+1,a+n+2,a+n+1) for j in range(m) for i in range(n) if (a:=j*(n+1)+i)>=0]
        return self.mesh(label,pts,faces,mat,smooth=True)

    def tufts(self,label,centres,mat='grass',height=.32,count=15,wind=(.1,0)):
        verts=[]
        faces=[]
        for a,b,c in centres:
            for _ in range(count):
                x,y=a+self.r(-.19,.19),b+self.r(-.19,.19)
                t=self.r(0,tau)
                r=self.r(.03,.11)
                w=self.r(.007,.029)
                h=height*self.r(.55,1.29)
                dx,dy=wind[0]*h+cos(t)*r,wind[1]*h+sin(t)*r
                i=len(verts)
                for m,n in [(0,-1),(0,1),(.65,.66),(.65,-.66),(1,0)]:
                    verts.append((x+dx*m**2+n*w*sin(t),y+dy*m**2-n*w*cos(t),c+h*m))
                faces.extend([(i,i+1,i+2,i+3),(i+3,i+2,i+4)])
        if verts:
            return self.mesh(label,verts,faces,mat)

    def tree(self,x,y,z,h=6,r=.29,foliage='leaf',lean=(.28,0),roots=False):
        def p(t):
            return (x+lean[0]*t,y+lean[1]*t,z+h*t)
        self.tube('干',p(-.045),p(.74),r,'bark',r*.51,n=10,bevel=0)
        for t in loop(5):
            radius=h*self.r(.12,.24)
            a=p(self.r(.36,.63))
            b=p(self.r(.65,.96))
            q=(b[0]+cos(t)*radius,b[1]+sin(t)*radius,b[2])
            self.tube('枝',a,q,r*.44,'bark',r*.11,n=7,bevel=0)
            if foliage:
                self.rock('树冠',q,(radius*.97,radius*.96,h*.16),foliage,8,.33)
            if roots:
                self.tube('根',p(.08),(x+cos(t)*r*4,y+sin(t)*r*4,z-.15),r*.6,'bark',.08,n=8,bevel=0)

    def lamp(self,label,loc,power,color='ffd69d',size=.45,at=None):
        data=bpy.data.lights.new(label,type='AREA' if at is not None else 'POINT')
        data.color=rgb(color)
        data.energy=power
        if at is not None:
            data.shape='DISK'
            data.size=size
        else:
            data.shadow_soft_size=size
        return self.item(label,data,loc,None if at is None else (Vector(at)-Vector(loc)).to_track_quat('-Z','Y'))

    def daylight(self,source=(-6,-3,6),energy=3.0,ambient=.5,color='ffe2bd',sky='bedafa',degrees=8):
        bg=next(n for n in self.scene.world.node_tree.nodes if n.type=='BACKGROUND')
        bg.inputs[0].default_value=(*rgb(sky),1)
        bg.inputs[1].default_value=ambient
        sun=bpy.data.lights.new('天光 · 主方向',type='SUN')
        sun.color=rgb(color)
        sun.energy=energy
        sun.angle=radians(degrees)
        self.item('天光 · 主方向',sun,source,(-Vector(source)).to_track_quat('-Z','Y'))

    def setup(self,origin,bounds,path,zones,ports,anchors,mask=()):
        self.layout.update(origin=origin,bounds=bounds,path=path,
            zones=[dict(name=n,area=area,fill=k) for n,k,area in zones],
            ports=[dict(name=n,xyz=loc,note=note) for n,loc,note in ports],
            anchors=[dict(name=n,xyz=loc) for n,loc in anchors],mask=list(mask))
        self.group('地标与接景')
        for n,pos in anchors:
            guide=self.item(n,None,pos)
            guide.empty_display_type='PLAIN_AXES'
            guide.empty_display_size=.32
        for n,pos,note in ports:
            guide=self.item(n,None,pos)
            guide.empty_display_type='CIRCLE'
            guide.empty_display_size=.40
            guide['说明']=note
        self.group('走位控制点')
        for i,p in enumerate(path):
            point=self.item(f'路线 · {i+1:02}',None,p)
            point.empty_display_size=.12
            point.empty_display_type='CIRCLE'

    def cameras(self,*rows):
        assert len(rows)==len(VIEWS)
        self.group('机位')
        if len(self.layout['cameras']):
            raise ValueError('Each location has a single camera list')
        self.add_cameras([(key,label,*row) for key,label,row in zip(VIEWS,LABELS,rows)])

    def add_cameras(self,rows):
        self.group('机位')
        for key,label,eye,target,lens in rows:
            if any(c['id']==key for c in self.layout['cameras']):
                raise ValueError('Duplicate camera '+key)
            cfg=bpy.data.cameras.new(key)
            cfg.lens=lens
            cfg.sensor_width=36
            cfg.clip_start=.045
            cfg.clip_end=650
            q=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
            cam=self.item(key+' · '+label,cfg,eye,q)
            cam['id']=key
            cam['瞄准点_m']=target
            cfg.dof.focus_distance=(Vector(target)-Vector(eye)).length
            if key=='front':
                self.scene.camera=cam
            self.layout['cameras'].append(dict(id=key,eye=eye,target=target,lens=lens,label=label))

    def structure(self, building, rooms, links, stations, branches, remove, notes):
        """Record one connected, furnished building and the approach to it, in the scene's own coordinates."""
        area=[]
        instance=self.key+'-A'
        for slug,name,kind,box,angles,features in rooms:
            area.append(dict(key=slug,name=name,kind=kind,bounds=box,views=angles.split(),features=features))
        portals=[]
        for n,i,j,p,axis,w,h,t,*rotation in links:
            portal=dict(name=n,fromRoom=i,toRoom=j,xyz=p,axis=axis,width=w,height=h,depth=t)
            if rotation:
                yaw,=rotation
                portal['yaw_rad']=float(yaw)
            portals.append(portal)
        cuts=[self.layers[k].name for k in remove]
        self.layout['structure']=dict(building=building,instance=instance,rooms=area,links=portals,
            stations=[dict(name=n,xyz=xyz,radius=r) for n,xyz,r in stations],
            branches=[dict(name=n,path=ps) for n,ps in branches],cutaway=cuts,notes=notes)
        self.group('通口 · 净宽和转身半径')
        for p in portals:
            ob=self.item('净空 · '+p['name'],None,Vector(p['xyz'])+Vector((0,0,p['height']/2)))
            ob.empty_display_type='CUBE'
            ob.empty_display_size=.5
            w,t=p['width'],p['depth']
            ob.scale=(*( (w,t) if p['axis']=='Y' else (t,w)),p['height'])
            ob.rotation_euler.z=p.get('yaw_rad',0.)
            ob['连接']=p['fromRoom']+' → '+p['toRoom']
        for n,p,r in stations:
            ob=self.item('站位 · '+n,None,p)
            ob.empty_display_type='CIRCLE'
            ob.empty_display_size=r
        for c in self.scene.objects:
            if c.type=='MESH':
                c['场地']=instance
            if c.type=='CAMERA':
                c['空间']=next((a['name'] for a in area if c['id'] in a['views']),'')
        self.scene['建筑']=building
        self.scene['实例']=instance
        self.scene['剖开屋面']=' · '.join(cuts)
