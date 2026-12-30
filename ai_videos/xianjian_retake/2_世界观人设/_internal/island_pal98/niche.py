"""西龛陈设和宫外两对护像。按原立像与坐像各自的莲座原点落位。"""
import sys,os,math
from math import cos,sin,tau,pi,radians,sqrt
import bpy,bmesh
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from sculpt import Stone
from stonefinish import finish,put
from memorial import camera
from supports import surface

def objects(s,part):
    return [o for o in s.objects if o.get('part','')==part]
def grouped(s):
    from collections import defaultdict
    result=defaultdict(list)
    for ob in s.objects:result[ob.get('part','')].append(ob)
    return result
def centre(o):
    return o.matrix_world@(sum((V(x)for x in o.bound_box),V())*.125)
def bounds(obs):
    pts=[o.matrix_world@V(p)for o in obs for p in o.bound_box]
    return [[round(f(q[i]for q in pts),6)for i in range(3)]for f in (min,max)]
def cam(s,m,key,eye,tgt,lens,like='course_gate_copper',near=.025):
    ob=s.objects.get(key)
    if ob is None:
        src=s.objects[like]
        ob=src.copy();ob.data=src.data.copy()
        ob.name=key;src.users_collection[0].objects.link(ob)
    ob.data.type='PERSP';ob.data.clip_start=near
    camera(s,m,key,eye,tgt,lens)
    return ob
def sculpture(s,m,areas=None):
    original=[
     ('宫中坐像',3.497,0,'cast',True),
     ('南侍者',3.177,0,'jade',False),('北侍者',3.177,0,'jade',False),
     ('门前西像',2.119,-pi/2,'moss',False),('门前东像',2.119,-pi/2,'moss',False),
     ('桥南西像',2.119,pi/2,'moss',False),('桥南东像',2.119,pi/2,'moss',False),
     ('水中观音',2.716,-pi/2,'lake',False)]
    poses=[];src=grouped(s);tags=set()
    for j,(title,h,turn,skin,sitting)in enumerate(original):
        tag='莲座底'+('.%03d'%j if j else '')
        o=s.objects.get(tag)
        if not o:continue
        part=o['part']
        if areas and part.split('.')[0]not in areas:continue
        poses.append((tag,part,o.users_collection[0],o.matrix_world.translation.copy(),h,turn,skin,sitting,title))
        tags.add(part)
    assert poses
    sculpture_bases=('洞天岸基','石埠面','台心','八角台身','八边包石')
    discard=[o for part in tags for o in src[part]if o.type in ('MESH','CURVE','FONT')and not o.name.startswith(sculpture_bases)]
    assert all('造像部位' not in o for o in discard)
    bpy.data.batch_remove(ids=discard)
    instanced={};record={};parts={}
    for tag,part,c,origin,h,turn,skin,sitting,title in poses:
        role=skin,sitting
        if role not in instanced:
            before=set(c.objects)
            Stone(part,c,origin,h,turn,skin,sitting).create(tag)
            pieces=[o for o in c.objects if o not in before]
            instanced[role]=pieces
        else:
            pieces=[]
            for src in instanced[role]:
                ob=src.copy();c.objects.link(ob)
                if src.name.startswith('莲座底'):ob.name=tag
                ob['part']=part;ob.location=origin;ob.rotation_euler.z=turn;ob.scale=(h,)*3
                pieces.append(ob)
        for x in pieces:
            x['像名']=title;x['母座']=tag
        parts[tag]=pieces
        assert len(pieces)>6 and s.objects.get(tag)
        record[tag]=dict(role=title,part=part,h=h,anchor=list(origin),azimuth=turn,
            pieces=len(pieces),polygons=sum(len(o.data.polygons)for o in pieces))
    bpy.context.view_layer.update()
    for tag,obs in parts.items():record[tag]['envelope']=bounds(obs)
    m['造像细节']=record
    if '莲座底.003'in record and '莲座底'in record:
        cam(s,m,'course_gate_west',(.4324,-12.115,1.529),(1.787,-10.262,1.492),50)
        cam(s,m,'course_shrine',(-4.88,15.38,3.04),(-10.34,15.40,3.325),55)
        cam(s,m,'course_hand',(-7.034,14.429,3.247),(-9.972,15.399,2.556),83)
    print('更新造像',[(tag,r['polygons'])for tag,r in record.items()],flush=True)

class Work:
    def __init__(self,col,part):
        self.c=col;self.part=part
    def mesh(self,name,vs,faces,mat,smooth=False,bevel=0):
        g=bpy.data.meshes.new(name)
        g.from_pydata(vs,[],faces);g.update()
        if mat:g.materials.append(mat)
        if smooth:g.polygons.foreach_set('use_smooth',[True]*len(faces))
        o=bpy.data.objects.new(name,g);self.c.objects.link(o);o['part']=self.part
        if bevel:
            mod=o.modifiers.new('磨边','BEVEL');mod.width=bevel;mod.segments=3;mod.harden_normals=True
            mod.limit_method='ANGLE'
            o.modifiers.new('整面','WEIGHTED_NORMAL')
        return o
    def box(self,name,pos,size,mat,r=.002):
        a,b,c=[v*.5 for v in size]
        vs=[(x*a,y*b,z*c)for z in (-1,1)for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        fs=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)]
        o=self.mesh(name,vs,fs,mat,False,r);o.location=pos
        return o
    def ell(self,name,center,rad,mat,tilt=(0,0,0),n=24,l=14):
        vs=[];fs=[]
        for j in range(1,l):
            a=j*pi/l
            for k in range(n):
                b=tau*k/n;vs.append((rad[0]*sin(a)*cos(b),rad[1]*sin(a)*sin(b),rad[2]*cos(a)))
                if j>1:
                    b0=(j-1)*n+k;b1=(j-1)*n+(k+1)%n
                    fs.append((b0-n,b0,b1,b1-n))
        top=len(vs);bot=top+1;off=top-n
        vs.extend([(0,0,rad[2]),(0,0,-rad[2])])
        fs.extend((k,(k+1)%n,top)for k in range(n))
        fs.extend((off+(k+1)%n,off+k,bot)for k in range(n))
        ob=self.mesh(name,vs,fs,mat,True);ob.location=center;ob.rotation_euler=tilt
        return ob
    def tube(self,name,knots,r,mat,n=12,loop=False):
        p=list(map(V,knots));vs=[];fs=[]
        if isinstance(r,(float,int)):r=[r]*len(p)
        normal=None
        for i,u in enumerate(p):
            t=(p[(i+1)%len(p)if loop else min(i+1,len(p)-1)]-p[i-1 if loop else max(i-1,0)]).normalized()
            if normal is None:normal=t.orthogonal().normalized()
            b=t.cross(normal).normalized();normal=b.cross(t).normalized()
            for k in range(n):
                a=k*tau/n;vs.append(tuple(u+(normal*cos(a)+b*sin(a))*r[i]))
                x=i*n+k;y=i*n+(k+1)%n
                if i<len(p)-1 or loop:fs.append((x,y,(y+n)%(len(p)*n),(x+n)%(len(p)*n)))
        if not loop:fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
        return self.mesh(name,vs,fs,mat,True)

def chest(s,m,opened):
    group=objects(s,'palace.relic')
    assert len(group)>=9
    W=Work(s.objects['木匣'].users_collection[0],'palace.relic')
    brass=s.objects['匣扣'].material_slots[0].material
    wood=s.objects['木匣'].material_slots[0].material
    base=s.objects['边角小石座'].material_slots[0].material
    edge=s.objects['石座沿'].material_slots[0].material
    dark=finish('古匣 · 内衬',['0C0A08','1E1311','321B10','502F16'],13,378,.00024,(.47,.68),(1.4,1,6.3))
    metal=finish('古匣 · 槌印',['181412','4D3322','86613A','BE9B5F'],18,561,.00032,(.264,.65),metal=.77)
    bpy.data.batch_remove(ids=group)
    # 游戏 95,42 是不可走格，站到相邻 96,42 或 95,43 可拿到扣环。
    x,y=-8.829,20.774
    center=V((x,y,0))
    def box(name,dx,dy,z,a,b,c,mat,bevel=.002):
        return W.box(name,(x+dx,y+dy,z),(a,b,c),mat,bevel)
    box('边角小石座',0,0,.449,.373,.527,.898,base,.010)
    box('石座沿',0,0,.881,.404,.567,.102,edge,.007)
    box('座下压边',0,0,.059,.395,.556,.105,edge,.006)
    box('座沿线',0,0,.812,.388,.541,.029,edge,.004)
    # 保持木匣原始定位点在箱体中心，底厚 19 毫米，四片榫接壁和内板有实际容积。
    vs=[];faces=[]
    for z,a,b in ((-.094,.172,.2535),(.094,.172,.2535),(.094,.154,.2355),(-.075,.154,.2355)):
        vs.extend([(i*a,j*b,z)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
    faces=[(3,2,1,0),(12,13,14,15)]
    for p in range(3):
        for i in range(4):
            u=p*4+i;v=p*4+(i+1)%4;faces.append((u,v,v+4,u+4))
    ob=W.mesh('木匣',vs,faces,wood,False,.00175);ob.location=(x,y,1.026)
    box('匣底内衬',0,0,.9528,.306,.469,.0033,dark,.001)
    hinge=V((x-.1735,y,1.121))
    lid=[box('匣盖',0,0,1.156,.347,.512,.07,wood,.004)]
    lid.append(box('铜合口',.174,0,1.126,.005,.510,.009,brass,.001))
    for sign in (-1,1):
        box('包角',.172,sign*.232,1.026,.008,.026,.181,metal)
        lid.append(box('匣盖包角',.174,sign*.232,1.156,.009,.026,.066,metal))
        for z in (.957,1.096,1.156):
            t=W.ell('角钉',(x+.1775,y+sign*.232,z),(.0031,.0046,.0046),brass,n=12,l=8)
            if z>1.12:lid.append(t)
        lid.append(box('铜束带',0,sign*.232,1.191,.337,.026,.0023,metal,.0007))
        W.tube('匣轴',[hinge+V((0,sign*.118,0)),hinge+V((0,sign*.196,0))],.0064,metal,20)
        box('轴叶',-.172,sign*.158,1.099,.0035,.077,.031,brass,.0015)
    box('匣扣',.178,0,1.078,.012,.053,.079,metal)
    box('铜鼻',.185,0,1.092,.013,.012,.013,brass)
    W.tube('铜环',[(x+.192,y+.024*cos(tau*i/30),1.07+.024*sin(tau*i/30))for i in range(30)],.00385,brass,10,True)
    lid.append(box('扣舌',.178,0,1.142,.010,.042,.034,metal))
    bpy.context.view_layer.update()
    openangle=90
    rot=Matrix.Translation(hinge)@Matrix.Rotation(-radians(openangle),4,'Y')@Matrix.Translation(-hinge)
    for o in lid:
        o['活动上盖']=True
        if opened:o.matrix_world=rot@o.matrix_world
    bpy.context.view_layer.update()
    m['匣体']=dict(hinge=list(hinge),opening=openangle if opened else 0,limit=openangle,base=[x,y,0],
        shift=[round(x+9.0776,6),round(y-20.78104,6)],inside=[.308,.471,.1655],lid=[o.name for o in lid],
        controls=[[96,42],[95,43]],note='从正东侧提环，向西翻盖。状态在不同工程，角度是机械极限区间的静态采样。')
    cam(s,m,'course_relic',(-7.289,19.852,1.773),(x,y,1.142),50)
    cam(s,m,'course_relic_side',(-8.441,19.400,1.316),(x,y,1.126),48)
    return chest_check(s,m)
def chest_check(s,m):
    data=m['匣体']
    case=objects(s,'palace.relic')
    x,y,_=data['base']
    walls=[w for w in objects(s,'palace.walls')+objects(s,'palace.doors') if w.type=='MESH'and
           (bounds([w])[0][0]<-8.34 and bounds([w])[1][1]>20.25 and bounds([w])[0][2]<1.85)]
    wall=surface(walls)
    pivot=V(data['hinge'])
    fixed=[];moving=[]
    for o in case:
        a=moving if o.get('活动上盖')else fixed
        a.extend(o.matrix_world@v.co for v in o.data.vertices)
    def clearance(points):return min(wall.find_nearest(p)[-1] for p in points)
    spacing=clearance(fixed)
    assert spacing>.008,spacing
    arc=[]
    posed=[Matrix.Rotation(radians(data['opening']),3,'Y')@(v-pivot)for v in moving]
    for n in range(data['limit']+1):
        q=Matrix.Rotation(-radians(n),3,'Y')
        pts=[pivot+q@v for v in posed]
        gap=clearance(pts)
        z=min(p.z for p in pts)
        assert gap>.006 and min(p.x for p in pts)>-9.1075 and max(p.y for p in pts)<21.1475 and z>=1.1205,(n,gap,z)
        arc.append([n,round(gap,6),round(z,6)])
    target=V((x+.192,y,1.07));access=[]
    for cell,pt in m['grid']['shuiyue']:
        if cell not in data['controls']:continue
        ax=V((pt[0],pt[1],1.307))
        aim=(target-ax).xy.normalized()
        ax.x-=aim.y*.128;ax.y+=aim.x*.128
        dist=(ax-target).length
        access.append([cell,list(ax),dist])
    assert len(access)==2 and min(x[2]for x in access)<.6
    result=dict(base=bounds(case),minFixedWallGap=spacing,arc=arc,opening=data['opening'],
        minMovingWallGap=min(r[1]for r in arc),shoulderToRing=access)
    print('匣盖行程',len(arc),result['minMovingWallGap'],spacing,'开',data['opening'],flush=True)
    return result
