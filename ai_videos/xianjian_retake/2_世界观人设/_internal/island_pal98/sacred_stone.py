"""莲台在水中立石，东侧凿出末步叶水口。像、题刻、袖与净瓶在原实例内可逐件实查。"""
import os,sys,math,hashlib,json,random,collections
sys.path.insert(0,os.path.dirname(__file__))
from math import sin,cos,tau,pi
import bpy,numpy as np
from mathutils import Vector as V,Matrix
from pathlib import Path
from levels import D,load,persist
from niche import Work,objects,bounds
from supports import surface
from sculpt import Stone,polar,vec,unit,curve
from fenlight import field
from waterstone import inspect_base
from raftfit import plan
from tidaline import waterline
from memorial import camera
from littoral import title

def positions(o):
    a=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',a.ravel())
    mat=np.asarray(o.matrix_world)
    return a@mat[:3,:3].T+mat[:3,3]

def place_data(o,g):
    # Keep material binding, original identity, collection and editor visibility.
    ma=[slot.material for slot in o.material_slots]
    o.data=g
    o.data.materials.clear()
    for t in ma:o.data.materials.append(t)
    for i,t in enumerate(ma):
        o.material_slots[i].link='DATA';o.material_slots[i].material=t
    g.update()

class Bodhisattva(Stone):
    def patch(self,points,shade=1.,cyclic=True,reverse=False,caps=False):
        if cyclic or caps:
            return super().patch(points,shade,cyclic,reverse,caps)
        # Hems return into the garment on all four margins. Round the lower edge into
        # a curved continuation of the fold instead of ending a plane at the waist.
        p=np.array(points,copy=True)
        h,w=p.shape[:2]
        t=np.linspace(0.,1.,h)[:,None];q=np.linspace(0.,1.,w)[None,:]
        scallop=np.sin(np.pi*q)
        if (h,w)==(81,52):
            p[:,:,2]-=t**3*(.033*scallop+.007*np.sin(2*pi*q))
            p[:,:,:2]*=1.-.117*t[:,:,None]**6
        if (h,w) in [(83,52),(105,54)]:
            p[:,:,2]-=t**2*(.043*scallop+.015*np.sin(2*pi*q))
            p[:,:,:2]*=1.-.062*t[:,:,None]**4
        if (h,w)==(90,45):
            p[:,:,2]-=.016*t**5*scallop
        points[:]=p
        # Build a supporting shell and three intermediate rings around the selvedge.
        n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        if reverse:n*=-1.
        thick=.0084 if w>=52 else .0058
        near=self.count
        super().patch(p,shade,False,reverse)
        far=self.count
        super().patch(p-n*thick,np.multiply(shade,.86),False,not reverse)
        ar=np.arange(h*w).reshape(h,w)
        order=np.r_[ar[0,:-1],ar[:-1,-1],ar[-1,:0:-1],ar[:0:-1,0]]
        if reverse:order=order[::-1]
        rim=p.reshape(-1,3)[order];nm=n.reshape(-1,3)[order]
        away=unit(np.cross(unit(np.roll(rim,-1,axis=0)-np.roll(rim,1,axis=0)),nm))
        first=near+order
        for theta in (pi/4,pi/2,pi*.75,pi):
            if theta==pi:last=far+order
            else:
                last=self.count+np.arange(len(order))
                v=rim+thick*.5*((cos(theta)-1)*nm+sin(theta)*away)
                self.verts.append(v.astype('float32'));self.shadow.append(np.full(len(v),.962,'f'))
                self.count+=len(v)
            self.faces.append(np.stack([np.roll(first,-1),first,last,np.roll(last,-1)],axis=1).astype('int32'))
            first=last

    def emit(self,name,style=None):
        if name in ('右袂','左袂','右手印','左手印'):
            # The master faces local +X. World west is the statue's right.
            for a in self.verts:a[:,1]*=-1
            self.faces=[np.ascontiguousarray(f[:,::-1]) for f in self.faces]
            name=('左' if name[0]=='右' else '右')+name[1:]
        o=super().emit(name,style)
        if o:
            o['像名']='水中观音';o['母座']='莲座底.007'
            self.new[name]=o
        return o

    def hand(self,wrist,palm,aim,normal,s):
        if s>0:
            return super().hand(wrist,palm,aim,normal,s)
        # Palm turned up; fingers curve round the foot, thumb supports the outer edge.
        a=np.array([.129,-.099,.465]);u=np.array([.049,.038,.014])
        super().hand(wrist,a,u,np.array([-.126,-.15,.985]),s)

    def flask(self,x,y,z):
        # Lathed hollow neck and foot. Rings cut into the same pale stone.
        profile=[(z,.011),(z,.015),(z+.0017,.016),(z+.005,.015),(z+.008,.012),
                 (z+.015,.019),(z+.026,.025),(z+.039,.0232),(z+.052,.0143),
                 (z+.061,.0091),(z+.075,.0067),(z+.085,.0069),(z+.088,.0093),
                 (z+.091,.0123),(z+.093,.0125),(z+.094,.0105),(z+.093,.0081),
                 (z+.09,.0074),(z+.081,.00465),(z+.073,.0047),(z+.067,.0033)]
        t,a=polar(68,118);v=curve(profile,t[:,0])
        r=v[:,1,None];h=v[:,0,None]
        self.patch(vec(x+r*np.cos(a),y+r*np.sin(a),h),np.where(t>.77,.58,.956),caps=True)
        for alt,rad,wire in [(.0063,.0148,.00112),(.055,.0121,.00111),(.058,.0107,.00081),(.0882,.0096,.00076)]:
            a=np.linspace(0,tau,71)
            self.strand(vec(x+rad*np.cos(a),y+rad*np.sin(a),z+alt),wire,normal=(0,0,1),sides=9)
        return self.emit('净瓶')

def recut(s,m):
    base=s.objects['莲座底.007'];part='maze.mercy';c=base.users_collection[0]
    src={o.get('造像部位'):o for o in objects(s,part) if o.get('母座')==base.name}
    b=m.get('造像细节',{}).get('莲座底.007')
    assert src['立像裙裾'] and len(src)>=17,(len(src),list(src))
    stone=Bodhisattva(part,c,base.location.copy(),2.716,-pi/2,'lake',False);stone.new={}
    stone.trunk();stone.sleeve(-1);stone.sleeve(1)
    for name,o in list(stone.new.items()):
        orig=src[name];assert orig.get('part')==o['part']
        if name in ('右袂','左袂','左手印','右手印','交领与细刻衣纹','裙褶重襞'):
            place_data(orig,o.data)
            orig['刻面说明']='石衣边缘圆转收口，右手举印，左手承瓶。'
        bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.update()
    hand=src['左手印'];h=surface([hand]);origin=base.matrix_world
    # Solve the contact height against the palm itself; the foot is buried 2 mm
    # into the highest point to stay integral in the four mesh reductions.
    marks=[]
    for r in (0,.005,.01,.014):
        for a in np.linspace(0,tau,24,endpoint=False):
            p=origin@V((.14+r*cos(a),.091+r*sin(a),.519))
            hit=h.ray_cast(p,(0,0,-1),.19)[0]
            if hit is not None:marks.append((origin.inverted()@hit).z)
    assert len(marks)>20,len(marks)
    flask=stone.flask(.14,.091,max(marks)-.00089)
    flask.data.materials.clear();flask.data.materials.append(hand.active_material)
    bpy.context.view_layer.update()
    hits=len(h.overlap(surface([flask])))
    assert hits,'净瓶须与托掌真实接触'
    pieces=[*src.values(),flask]
    if b:
        b.update(pieces=len(pieces),polygons=sum(len(o.data.polygons)for o in pieces),envelope=bounds(pieces))
    m['净瓶与手印']=dict(朝向='正面朝南，像右手在西侧举印，左手在东侧托瓶。属定装细节推断。',承瓶=flask.name,托掌=hand.name,手印=src['右手印'].name,
                       掌面读数=len(marks),承托相交三角对=hits,瓶底高=round((origin@V((.14,.091,max(marks)-.00089))).z,6))
    print('瓶',m['净瓶与手印'],flush=True)

def prisms(o,blocks):
    """Re-cut the apron using closed slabs in world space, incised bays always stop before the travel leaf."""
    vs=[];fs=[];M=o.matrix_world.inverted()
    for pts,z1,z2 in blocks:
        a=sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(pts,pts[1:]+pts[:1]))
        pts=pts if a>0 else pts[::-1]
        k=len(pts);beg=len(vs)
        for z in [z1,z2]:
            vs.extend([tuple(M@V((X+x,Y+y,z)))for x,y in pts])
        fs.append(tuple(range(beg,beg+k))[::-1]);fs.append(tuple(range(beg+k,beg+k*2)))
        for i in range(k):
            j=beg+i;n=beg+(i+1)%k
            fs.append((j,n,n+k,j+k))
    g=bpy.data.meshes.new('莲台石作 · '+o.name)
    g.from_pydata(vs,[],fs);g.update()
    o.modifiers.clear()
    place_data(o,g)

def brighten(mat,factors,constant=0.0):
    if not mat or not mat.use_nodes:return
    nt=mat.node_tree;nodes=nt.nodes
    for bs in [x for x in list(nodes) if x.type=='BSDF_PRINCIPLED']:
        sock=bs.inputs['Base Color']
        mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        mix.inputs[2].default_value=(*factors,1)
        mix.location=(bs.location.x-260,bs.location.y+290)
        if sock.is_linked:nt.links.new(sock.links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=sock.default_value
        tail=mix.outputs[0]
        if constant:
            tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='ADD'
            tint.location=(bs.location.x-85,bs.location.y+320)
            tint.inputs[0].default_value=1.
            tint.inputs[2].default_value=(constant,constant,constant*.925,1.)
            nt.links.new(tail,tint.inputs[1]);tail=tint.outputs[0]
        nt.links.new(tail,sock)

def localstone(s):
    old={}
    for o in objects(s,'maze.mercy'):
        if o.type!='MESH' or not o.active_material:continue
        mat=o.active_material
        isfloor=o.name.startswith(('台心','八角台身','八边包石'))
        if not isfloor and '水际观音' not in mat.name:continue
        label='座面'if o.name.startswith('台心')else '石沿'if isfloor else'石像'
        code=(label,mat.name)
        if code not in old:
            target=mat.copy();target.name=mat.name+' · 水中月色'+label
            if label=='座面':brighten(target,(1.63,1.51,1.57),.051)
            elif label=='石沿':brighten(target,(1.41,1.38,1.33),.02)
            else:brighten(target,(1.342,1.326,1.239),.035)
            old[code]=target
        for slot in o.material_slots:
            slot.link='OBJECT';slot.material=old[code]
        assert o.active_material==old[code]
    print('石材',list(old.keys()),flush=True)

def octagon(x,y):
    return [(x*cos(pi/8+tau*i/8),y*sin(pi/8+tau*i/8))for i in range(8)]

def steps(s,m):
    global X,Y
    seat=s.objects['莲座底.007']
    X,Y,Z=seat.location
    part=objects(s,'maze.mercy')
    body,=[o for o in part if o.name.startswith('八角台身')]
    terrace,=[o for o in part if o.name.startswith('台心')]
    caps=[o for o in part if o.name.startswith('八边包石')]
    assert len(caps)==8
    # The aperture is 95 cm across. At (40,-11), the 77 cm leaf stays
    # in the water. Keep the original south action strip, datum and entry.
    A=1.252;B=.519;C=.473;D0=.457
    ring=[(A,C),(A,B),(B,A),(-B,A),(-A,B),(-A,-B),(-B,-A),(B,-A),(A,-B),(A,-C),(D0,-C),(D0,C)]
    prisms(body,[(ring,-1.207,.00898)])
    def rect(x0,y0,x1,y1):
        return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    blocks=[]
    def slab(p):
        x=sum(q[0]for q in p)/len(p);y=sum(q[1]for q in p)/len(p)
        # About 2 mm separation with the mortar course visible at each joint.
        q=[(x+(a-x)*.996,y+(b-y)*.996)for a,b in p]
        blocks.append((q,.0094,.027))
    s0=.462;a=1.153
    blocks.append((ring,.00898,.013))
    slab(rect(-s0,-s0,.453,s0))
    slab(rect(-a,-s0,-s0,s0))
    for sign in (-1,1):
        # One row of squared blocks and two corner blocks. Leave the water pocket unpaved.
        b=sign*s0;c=sign*a
        slab(rect(-s0,b,s0,c))
        slab([(-a,b),(-s0,b),(-s0,c)])
        slab([(a,sign*C),(s0,sign*C),(s0,c)])
    # Compression bed flush to the basal contact plane (radius 410 mm).
    blocks.append(([(.419*cos(i*tau/108),.419*sin(i*tau/108))for i in range(108)],.02696,Z))
    prisms(terrace,blocks)
    terrace['承台']='揭露东侧两片水叶。拱口深至像东457毫米处，补11毫米高实石承层，贴合莲座底面。'
    # Rake coping stones in plan. Partial returns frame the two sides of the water inlet.
    for o in caps:
        i=round(math.atan2(o.location.y-Y,o.location.x-X)/(pi/4))%8
        pieces=[]
        if i==0:
            pieces.append((rect(.421,-C,.457,C),.013,.039))
            for a0 in [1,-1]:
                pieces.append((rect(.456,a0*C,1.168,a0*.518),.017,.05))
        else:
            a0=i*pi/4
            def turn(u,v):return (u*cos(a0)-v*sin(a0),u*sin(a0)+v*cos(a0))
            shape=[turn(u,v)for u,v in [(1.145,-.4733),(1.246,-.5145),(1.246,.5145),(1.145,.4733)]]
            pieces.append((shape,.006,.058))
        prisms(o,pieces)
    bpy.context.view_layer.update()
    # The live registration co-ordinates, not a decorative stand-in, drive every probe.
    d=plan(s);a=d[40,-11];n=d[41,-11]
    terrain=surface([body,terrace,*caps])
    clear=[]
    for o in (a,n):
        k=sum(terrain.ray_cast(V(p)+V((0,0,-.002)),(0,0,1),.53)[0]is not None for p in positions(o))
        assert k==0 and not terrain.overlap(surface([o])),(o.name,k)
        clear.append(dict(格=list(o['cell']),浮叶=o.name,顶点=len(o.data.vertices),上方覆石=k))
    above=surface([seat]);foundation=surface([terrace]);cuts=[]
    for i in range(72):
        for rad in (.0,.07,.13,.21,.271,.324):
            a0=i*tau/72
            p=(X+rad*cos(a0),Y+rad*sin(a0),Z-.00034)
            # The bearing surface is immediately above the start point.
            lo=foundation.ray_cast((p[0],p[1],Z+.005),(0,0,-1),.045)[0]
            hi=above.ray_cast((p[0],p[1],Z-.004),(0,0,1),.04)[0]
            if lo is not None and hi is not None:cuts.append(hi.z-lo.z)
    assert len(cuts)>=350 and max(map(abs,cuts))<.0001,(len(cuts),min(cuts),max(cuts))
    m['莲台东缺口']=dict(设计推断='读字点东侧留凹形水口，步叶原位。八角台的边线、拼缝和承台厚度按人体尺度与末步叶宽推断。',接近=clear,承台厚米=round(Z-.027,6),贴座样本=len(cuts),最大缝米=max(map(abs,cuts)))
    print(m['莲台东缺口'],flush=True)

def water_plants(s,m):
    # The decorative roots are independent of the 353 game markers. Rebuild the
    # blade around each measured node, retaining the root in the water.
    count=0;seeds=[];parts=[]
    for o in objects(s,'maze.flora'):
        if o.type!='MESH' or not o.name.startswith('根茎及纹脉 · 花与小浮叶')or not o.active_material or '贴水睡莲'not in o.active_material.name:continue
        raw=positions(o)
        assert len(raw)%105==0
        if min(np.hypot(raw[::105,0]-X,raw[::105,1]-Y))>12.:continue
        vs=[];fs=[];back=o.matrix_world.inverted()
        def point(xyz):
            vs.append(tuple(back@V(xyz)))
            return len(vs)-1
        for j in range(0,len(raw),105):
            orig=raw[j:j+105];x,y,z=map(float,orig[0])
            assert np.linalg.norm(orig[::7]-orig[0],axis=1).max()<.00021
            rad=float(np.max(np.hypot(orig[:,0]-x,orig[:,1]-y)))*.933
            angle=tau*(.5+.49*sin(x*4.913+y*1.23))
            seeds.append((round(x,5),round(y,5),round(z,6),round(rad,4)))
            n=96;top=point((x,y,z+.0041));layers=[]
            def leaf(t,a,drop=0.):
                r=rad*t*(.967+.025*cos(3*a+angle)+.021*sin(7*a)+.012*sin(11*a-1.12)+.0043*sin(17*a+angle))
                u=angle+.13*(1-t)+a
                h=(.0041+.00476*sin(pi*t)+t**3*(.0087+.0063*sin(4*a+angle)+.00213*cos(9*a))+
                   .0023*sin(pi*t)*sin(15*a+1.27*t)+.00212*sin(2*a)*t)
                return (x+r*cos(u),y+.931*r*sin(u),z+h-drop)
            for t,drop in [(.054,0),(.113,0),(.274,0),(.437,0),(.613,0),(.811,0),(.886,0),(.961,0),(.984,0),(1,.0013),(.995,.0039),(.931,.005),(.79,.007),(.51,.007),(.2,.009)]:
                ring=[point(leaf(t,.08+i*(tau-.16)/n,drop)) for i in range(n+1)]
                if not layers:
                    for i in range(n):fs.append((top,ring[i],ring[i+1]))
                else:
                    old=layers[-1]
                    for i in range(n):fs.append((old[i],ring[i],ring[i+1],old[i+1]))
                layers.append(ring)
            bottom=point((x,y,z-.0094))
            fs.extend((bottom,ring[i+1],ring[i])for i in range(n))
            for k in [0,-1]:
                # The radial lip rolls back all the way into the petiole.
                chain=[top]+[r[k]for r in layers]+[bottom]
                spine=point(leaf(.515,.08 if k==0 else tau-.08,.0039))
                for a,b in zip(chain,chain[1:]+chain[:1]):fs.append((b,a,spine) if k==0 else (a,b,spine))
            count+=1
        g=bpy.data.meshes.new('水莲 · 细脉与内卷边')
        g.from_pydata(vs,[],fs);g.update()
        g.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool))
        place_data(o,g);parts.append(o.name)
    assert count>=3
    m['莲台近水伴叶']=dict(数量=count,叶根与半径=seeds,对象=parts,轮缘分段=96)
    print('水生叶',count,flush=True)

def daylight(s):
    # Broad, cold return from the north sky brings out the carving on the back.
    col=s.objects['莲座底.007'].users_collection[0]
    for name,power,span,pos,colr in [('西北天光',1126,5.3,(-2.3,3.9,4.3),(.85,.924,1.0)),('东面石色',367,4.2,(3.8,-.47,2.9),(1.,.915,.8))]:
        l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=span;l.color=colr
        l.specular_factor=.16
        a=bpy.data.objects.new('莲台 · '+name,l);col.objects.link(a)
        a['part']='maze.mercy';a.location=V((X,Y,0))+V(pos)
        a.rotation_euler=(V((X,Y,1.25))-a.location).to_track_quat('-Z','Y').to_euler()
    ocean=next(o for o in objects(s,'outside.ocean')if title(o)=='外海及莲湖')
    mt=ocean.active_material
    if mt and mt.use_nodes:
        nt=mt.node_tree;nodes=nt.nodes
        print('水面',mt.name,[n.type for n in nodes if 'BSDF'in n.type or n.type=='TEX_IMAGE'],flush=True)
        # Vary the water body's own diffuse / rough reflection locally. Leave the
        # world, exposure and original wind normals untouched across its uses.
        for bs in [n for n in list(nodes)if n.type=='BSDF_PRINCIPLED']:
            pos=nodes.new('ShaderNodeNewGeometry')
            metric=nodes.new('ShaderNodeVectorMath');metric.operation='DISTANCE'
            nt.links.new(pos.outputs['Position'],metric.inputs[0])
            metric.inputs[1].default_value=(X,Y,-.1)
            fall=nodes.new('ShaderNodeMapRange');fall.clamp=True;fall.interpolation_type='SMOOTHSTEP'
            nt.links.new(metric.outputs['Value'],fall.inputs[0])
            for i,v in enumerate((4.8,17.,.53,0),1):fall.inputs[i].default_value=v
            mix=nodes.new('ShaderNodeMixRGB')
            sock=bs.inputs['Base Color']
            if sock.is_linked:nt.links.new(sock.links[0].from_socket,mix.inputs[1])
            else:mix.inputs[1].default_value=sock.default_value
            mix.inputs[2].default_value=(.133,.247,.315,1.)
            nt.links.new(fall.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],sock)
            for i,n in enumerate((pos,metric,fall,mix)):n.location=(bs.location.x-999+i*226,bs.location.y-807)
    bpy.context.view_layer.update()

def finish(s,m,k):
    steps(s,m);recut(s,m);water_plants(s,m);localstone(s);daylight(s)
    bpy.context.view_layer.update()
    if k in ('mercy','maze','maze_six','maze_open'):
        assert m['水面格心']==waterline(s,m)
        inspect_base(s,m)
    sig=field(s)
    if '水陆共景'in m:m['水陆共景']=sig
    print('约定网格',k,sig['指纹'],flush=True)
    for key in ('莲台东缺口','净瓶与手印','莲台近水伴叶','造像细节'):
        if key in m:m[key]=json.loads(json.dumps(m[key],default=lambda x:x.item()))
    json.dumps(m)
    return sig

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        finish(s,m,k)
        persist(folder,k,s,m)
